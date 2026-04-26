"use client";

import { useEffect, useMemo, useState } from "react";

type HealthResponse = {
  status: string;
  model_loaded: boolean;
  customers_loaded: number;
  startup_error?: string | null;
};

type DashboardStats = {
  total_customers: number;
  churn_rate: number;
  at_risk_count: number;
  model_auc: number;
  model_accuracy: number;
  model_f1: number;
  model_precision: number;
  model_recall: number;
};

type RiskBucket = {
  range_label: string;
  count: number;
};

type RiskDistribution = {
  buckets: RiskBucket[];
};

type TopAtRiskCustomer = {
  customer_index: number;
  churn_probability: number;
  risk_tier: string;
  tenure?: number;
  monthly_charges?: number;
  contract_type?: string;
  total_services?: number;
};

type TopAtRiskResponse = {
  customers: TopAtRiskCustomer[];
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function metric(value: number): string {
  return Number.isFinite(value) ? value.toFixed(3) : "-";
}

function currency(value?: number): string {
  if (value === undefined || value === null || !Number.isFinite(value)) {
    return "-";
  }
  return `$${value.toFixed(2)}`;
}

export default function HomePage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [riskDistribution, setRiskDistribution] = useState<RiskBucket[]>([]);
  const [topAtRisk, setTopAtRisk] = useState<TopAtRiskCustomer[]>([]);
  const [lastRefreshed, setLastRefreshed] = useState<string>("-");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    async function load() {
      setLoading(true);
      setError(null);

      try {
        const [healthRes, statsRes, riskRes, topRes] = await Promise.all([
          fetch(`${API_BASE}/api/health`),
          fetch(`${API_BASE}/api/dashboard/stats`),
          fetch(`${API_BASE}/api/dashboard/risk-distribution`),
          fetch(`${API_BASE}/api/dashboard/top-at-risk?limit=10`),
        ]);

        const healthPayload = (await healthRes.json()) as HealthResponse;
        if (!mounted) {
          return;
        }
        setHealth(healthPayload);

        if (!healthPayload.model_loaded) {
          setError(
            healthPayload.startup_error
              ? `Model is not loaded: ${healthPayload.startup_error}`
              : "Model is not loaded. Train once with: python run.py --mode full"
          );
          setLoading(false);
          return;
        }

        if (!statsRes.ok || !riskRes.ok || !topRes.ok) {
          throw new Error("One or more dashboard endpoints failed.");
        }

        const statsPayload = (await statsRes.json()) as DashboardStats;
        const riskPayload = (await riskRes.json()) as RiskDistribution;
        const topPayload = (await topRes.json()) as TopAtRiskResponse;

        if (!mounted) {
          return;
        }

        setStats(statsPayload);
        setRiskDistribution(riskPayload.buckets ?? []);
        setTopAtRisk(topPayload.customers ?? []);
        setLastRefreshed(new Date().toLocaleString());
      } catch (err) {
        if (!mounted) {
          return;
        }
        const message = err instanceof Error ? err.message : "Failed to load dashboard data.";
        setError(message);
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    load();
    return () => {
      mounted = false;
    };
  }, []);

  const maxRiskCount = useMemo(() => {
    if (!riskDistribution.length) {
      return 1;
    }
    return Math.max(...riskDistribution.map((bucket) => bucket.count), 1);
  }, [riskDistribution]);

  return (
    <main className="page-shell">
      <section className="hero">
        <p className="eyebrow">ChurnShield</p>
        <h1>Customer Churn Command Center</h1>
        <p className="subhead">
          Live telemetry from the FastAPI scoring backend for churn risk, model health, and at-risk account triage.
        </p>
        <p className="api-source">API: {API_BASE}</p>
      </section>

      <section className="status-row">
        <article className="status-card">
          <h2>Service</h2>
          <p className={`status-pill ${health?.model_loaded ? "ok" : "warn"}`}>
            {health ? `${health.status} / model ${health.model_loaded ? "ready" : "not-ready"}` : "loading"}
          </p>
          <p className="muted">Customers loaded: {health?.customers_loaded ?? 0}</p>
          <p className="muted">Last refreshed: {lastRefreshed}</p>
        </article>
        <article className="status-card">
          <h2>Runtime Note</h2>
          <p className="muted">
            {error
              ? error
              : "Backend responded successfully. Dashboard cards are fed by /api/dashboard/* endpoints."}
          </p>
        </article>
      </section>

      {loading && <p className="loading">Loading dashboard data...</p>}

      {!loading && !error && stats && (
        <>
          <section className="kpi-grid">
            <article className="kpi"><span>Total Customers</span><strong>{stats.total_customers}</strong></article>
            <article className="kpi"><span>Churn Rate</span><strong>{stats.churn_rate.toFixed(2)}%</strong></article>
            <article className="kpi"><span>At-Risk Accounts</span><strong>{stats.at_risk_count}</strong></article>
            <article className="kpi"><span>AUC</span><strong>{metric(stats.model_auc)}</strong></article>
            <article className="kpi"><span>Accuracy</span><strong>{metric(stats.model_accuracy)}</strong></article>
            <article className="kpi"><span>F1 Score</span><strong>{metric(stats.model_f1)}</strong></article>
            <article className="kpi"><span>Precision</span><strong>{metric(stats.model_precision)}</strong></article>
            <article className="kpi"><span>Recall</span><strong>{metric(stats.model_recall)}</strong></article>
          </section>

          <section className="panel-grid">
            <article className="panel">
              <h3>Risk Distribution</h3>
              <div className="bars">
                {riskDistribution.map((bucket) => (
                  <div key={bucket.range_label} className="bar-row">
                    <span>{bucket.range_label}</span>
                    <div className="bar-track">
                      <div
                        className="bar-fill"
                        style={{ width: `${(bucket.count / maxRiskCount) * 100}%` }}
                      />
                    </div>
                    <strong>{bucket.count}</strong>
                  </div>
                ))}
              </div>
            </article>

            <article className="panel">
              <h3>Top 10 At-Risk Customers</h3>
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Customer</th>
                      <th>Probability</th>
                      <th>Tier</th>
                      <th>Tenure</th>
                      <th>Monthly Charges</th>
                      <th>Contract</th>
                      <th>Services</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topAtRisk.map((customer) => (
                      <tr key={customer.customer_index}>
                        <td>#{customer.customer_index}</td>
                        <td>{customer.churn_probability.toFixed(4)}</td>
                        <td>{customer.risk_tier}</td>
                        <td>{customer.tenure ?? "-"}</td>
                        <td>{currency(customer.monthly_charges)}</td>
                        <td>{customer.contract_type ?? "-"}</td>
                        <td>{customer.total_services ?? 0}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </article>
          </section>
        </>
      )}
    </main>
  );
}
