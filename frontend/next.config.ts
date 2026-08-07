import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Transpilar el runtime de CopilotKit para que Turbopack procese sus imports de pino
  transpilePackages: [
    "@copilotkit/runtime",
    "@copilotkit/shared",
    "@copilotkit/react-core",
    "@copilotkit/react-ui",
  ],
  // Dejar esta lista vacía para evitar que externalice pino con hashes virtuales
  serverExternalPackages: [],
};

export default nextConfig;
