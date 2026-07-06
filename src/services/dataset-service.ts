import type { FeatureSnapshot } from "@prisma/client";
import { randomUUID } from "node:crypto";
import Papa from "papaparse";
import { prisma } from "@/lib/prisma";
import { invalidateCache } from "@/lib/cache";
import { listDatasets } from "@/repositories/dataset-repository";
import { writeAuditEvent } from "@/services/audit-service";
import { churnProbability, crossSellScore, explanationSummaries, riskTier } from "@/services/scoring-service";

type UploadRow = {
  customer_id?: string;
  customer_name?: string;
  segment?: string;
  mrr?: string;
  snapshot_month?: string;
  usage_30d?: string;
  usage_delta_pct?: string;
  support_tickets_30d?: string;
  tenure_months?: string;
  payment_failures_90d?: string;
  nps?: string;
};

export { listDatasets };

export async function processDatasetUpload(input: {
  organizationId: string;
  actorId: string;
  name: string;
  fileName: string;
  fileText: string;
}) {
  const parsed = Papa.parse<UploadRow>(input.fileText, { header: true, skipEmptyLines: true });
  if (parsed.errors.length) {
    throw Object.assign(new Error("CSV could not be parsed."), { status: 400 });
  }

  const required = ["customer_id", "customer_name", "segment", "mrr", "snapshot_month", "usage_30d", "usage_delta_pct"];
  const firstRow = parsed.data[0] ?? {};
  const missing = required.filter((column) => !(column in firstRow));
  if (missing.length) {
    throw Object.assign(new Error(`Missing required columns: ${missing.join(", ")}`), { status: 400 });
  }

  const dataset = await prisma.dataset.create({
    data: {
      id: `dataset-${randomUUID()}`,
      organizationId: input.organizationId,
      name: input.name,
      status: "uploaded",
      rowCount: parsed.data.length,
      uploadedById: input.actorId
    }
  });

  await writeAuditEvent({
    organizationId: input.organizationId,
    actorId: input.actorId,
    eventType: "dataset_uploaded",
    entityType: "dataset",
    entityId: dataset.id,
    metadata: { rowCount: parsed.data.length, fileName: input.fileName }
  });

  let modelVersion = await prisma.modelVersion.findFirst({
    where: { organizationId: input.organizationId },
    orderBy: { createdAt: "desc" }
  });
  if (!modelVersion) {
    modelVersion = await prisma.modelVersion.create({
      data: {
        id: `model-${randomUUID()}`,
        organizationId: input.organizationId,
        version: "temporal-xgb-v1",
        samplingStrategy: "SMOTE-ENN minority cleanup metadata",
        lossStrategy: "custom_loss_weighted_recall",
        minAccuracy: 0.85
      }
    });
  }

  const processedItems: Array<{
    customer: { id: string; segment: string };
    snapshot: FeatureSnapshot;
    probability: number;
  }> = [];

  for (const row of parsed.data) {
    if (!row.customer_id) continue;

    let segment: "smb" | "mid_market" | "enterprise" = "smb";
    const rawSeg = (row.segment || "").toLowerCase().trim();
    if (rawSeg.includes("enterprise")) {
      segment = "enterprise";
    } else if (rawSeg.includes("mid") || rawSeg.includes("market")) {
      segment = "mid_market";
    }

    let customer = await prisma.customer.findFirst({
      where: {
        organizationId: input.organizationId,
        externalId: row.customer_id
      }
    });

    if (!customer) {
      customer = await prisma.customer.create({
        data: {
          id: `cust-${randomUUID()}`,
          organizationId: input.organizationId,
          externalId: row.customer_id,
          name: row.customer_name || `Customer ${row.customer_id}`,
          segment,
          mrr: parseFloat(row.mrr || "0"),
          status: "active"
        }
      });
    } else {
      customer = await prisma.customer.update({
        where: { id: customer.id },
        data: {
          name: row.customer_name || customer.name,
          segment,
          mrr: row.mrr ? parseFloat(row.mrr) : customer.mrr
        }
      });
    }

    const snapshotMonth = row.snapshot_month || new Date().toISOString().substring(0, 7);
    const usageDeltaPct = parseFloat(row.usage_delta_pct || "0");
    const usage30d = parseInt(row.usage_30d || "0", 10);
    const supportTickets30d = parseInt(row.support_tickets_30d || "0", 10);
    const tenureMonths = parseInt(row.tenure_months || "0", 10);
    const paymentFailures90d = parseInt(row.payment_failures_90d || "0", 10);
    const nps = row.nps ? parseInt(row.nps, 10) : null;

    let snapshot = await prisma.featureSnapshot.findFirst({
      where: { customerId: customer.id, snapshotMonth }
    });

    const snapshotData = {
      organizationId: input.organizationId,
      datasetId: dataset.id,
      customerId: customer.id,
      snapshotMonth,
      usage30d,
      usageDeltaPct,
      supportTickets30d,
      nps,
      tenureMonths,
      paymentFailures90d
    };

    if (!snapshot) {
      snapshot = await prisma.featureSnapshot.create({
        data: { id: `snap-${randomUUID()}`, ...snapshotData }
      });
    } else {
      snapshot = await prisma.featureSnapshot.update({
        where: { id: snapshot.id },
        data: snapshotData
      });
    }

    processedItems.push({
      customer,
      snapshot,
      probability: churnProbability(snapshot)
    });
  }

  processedItems.sort((a, b) => b.probability - a.probability);
  const topRiskCutoff = Math.max(1, Math.ceil(processedItems.length * 0.05));

  const scoringRun = await prisma.scoringRun.create({
    data: {
      id: `scoring-${randomUUID()}`,
      organizationId: input.organizationId,
      datasetId: dataset.id,
      modelVersionId: modelVersion.id,
      status: "completed"
    }
  });

  for (let i = 0; i < processedItems.length; i++) {
    const item = processedItems[i];
    const isTopRisk = i < topRiskCutoff;
    const tier = riskTier(item.probability);

    const score = await prisma.score.create({
      data: {
        id: `score-${randomUUID()}`,
        organizationId: input.organizationId,
        scoringRunId: scoringRun.id,
        customerId: item.customer.id,
        churnProbability: item.probability,
        riskTier: tier,
        isTopRisk,
        confidence: Number((0.78 + Math.min(0.14, item.snapshot.tenureMonths / 300)).toFixed(2))
      }
    });

    const explanations = explanationSummaries(item.snapshot);
    await prisma.explanation.createMany({
      data: explanations.map((exp) => ({
        id: `explain-${randomUUID()}`,
        scoreId: score.id,
        feature: exp.feature,
        direction: exp.direction,
        magnitude: exp.magnitude,
        summary: exp.summary
      }))
    });

    const csScore = crossSellScore({
      churnProbability: item.probability,
      usageDeltaPct: item.snapshot.usageDeltaPct,
      tenureMonths: item.snapshot.tenureMonths,
      paymentFailures90d: item.snapshot.paymentFailures90d
    });
    const rules = ["usage_maturity", "segment_fit"];
    if (item.probability >= 0.8) {
      rules.push("save_before_expand");
    } else {
      rules.push("low_billing_friction");
    }

    await prisma.recommendation.create({
      data: {
        id: `rec-${randomUUID()}`,
        organizationId: input.organizationId,
        scoreId: score.id,
        customerId: item.customer.id,
        product: item.customer.segment === "enterprise" ? "Enterprise Insights Pack" : "Automation Add-on",
        score: csScore,
        rulesFired: JSON.stringify(rules),
        status: "open"
      }
    });
  }

  await prisma.dataset.update({
    where: { id: dataset.id },
    data: { status: "processed" }
  });

  await writeAuditEvent({
    organizationId: input.organizationId,
    actorId: input.actorId,
    eventType: "dataset_processed",
    entityType: "dataset",
    entityId: dataset.id,
    metadata: { scoringRunId: scoringRun.id, scoredAccountsCount: processedItems.length }
  });

  invalidateCache(`dashboard:${input.organizationId}`);

  return { datasetId: dataset.id, rowCount: parsed.data.length, scoringRunId: scoringRun.id };
}
