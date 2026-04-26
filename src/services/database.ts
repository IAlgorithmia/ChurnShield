import { Pool, type PoolClient, type QueryResult, type QueryResultRow } from "pg";

import { logger } from "@/utils/logger";

const DEFAULT_POOL_SIZE = 10;

class DatabaseClient {
  private readonly pool: Pool;

  constructor() {
    const connectionString = process.env.DATABASE_URL;
    if (!connectionString) {
      throw new Error("DATABASE_URL is required to initialize the database client");
    }

    const maxConnections = Number(process.env.DB_POOL_MAX ?? DEFAULT_POOL_SIZE);
    const poolConfig: {
      connectionString: string;
      max: number;
      ssl?: {
        rejectUnauthorized: boolean;
      };
    } = {
      connectionString,
      max: Number.isFinite(maxConnections) && maxConnections > 0 ? maxConnections : DEFAULT_POOL_SIZE,
    };

    if (process.env.NODE_ENV === "production") {
      poolConfig.ssl = {
        rejectUnauthorized: false,
      };
    }

    this.pool = new Pool(poolConfig);
  }

  async query<T extends QueryResultRow = QueryResultRow>(
    sql: string,
    params: readonly unknown[] = [],
  ): Promise<QueryResult<T>> {
    try {
      return await this.pool.query<T>(sql, params);
    } catch (error) {
      logger.error("Database query failed", {
        queryPreview: sql.slice(0, 120),
        error: error instanceof Error ? error.message : String(error),
      });
      throw error;
    }
  }

  async withTransaction<T>(fn: (client: PoolClient) => Promise<T>): Promise<T> {
    const client = await this.pool.connect();

    try {
      await client.query("BEGIN");
      const result = await fn(client);
      await client.query("COMMIT");
      return result;
    } catch (error) {
      await client.query("ROLLBACK");
      logger.error("Transaction rolled back", {
        error: error instanceof Error ? error.message : String(error),
      });
      throw error;
    } finally {
      client.release();
    }
  }

  async healthCheck(): Promise<boolean> {
    try {
      await this.pool.query("SELECT 1");
      return true;
    } catch (error) {
      logger.error("Database health check failed", {
        error: error instanceof Error ? error.message : String(error),
      });
      return false;
    }
  }
}

let singleton: DatabaseClient | null = null;

export function getDatabaseClient(): DatabaseClient {
  if (!singleton) {
    singleton = new DatabaseClient();
  }

  return singleton;
}
