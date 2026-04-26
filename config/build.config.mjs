const buildConfig = {
    frontend: {
        framework: "nextjs",
        outputMode: "standalone",
        healthcheckPath: "/api/health",
        port: 3000,
    },
    backend: {
        framework: "fastapi",
        port: 8000,
    },
    deployment: {
        containerOrchestrator: "docker-compose",
        command: "docker compose -f docker-compose.yml up -d --build",
    },
};

export default buildConfig;
