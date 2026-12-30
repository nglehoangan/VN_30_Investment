import type { NextConfig } from "next";
const config: NextConfig = {
  async redirects() {
    return ["/company-assessment", "/api/company-assessment"].flatMap(base => [
      {source: base + "/:ticker/research", destination: base + "/:ticker?view=research", permanent: true},
      {source: base + "/legacy/:ticker", destination: base + "/:ticker?view=company", permanent: true},
      ...["tcb-delegated","tcb-personal-mac"].map(link => ({
        source: base + "/" + link, destination: base + "/TCB?view=company", permanent: true
      }))
    ]);
  },
  // Preserve the SQLite adapter's native binding resolution in server builds.
  serverExternalPackages: ["@prisma/adapter-better-sqlite3"],
  // Local financial evidence is supplied at runtime, never packaged with the app.
  outputFileTracingExcludes: {
    "/*": ["./data/**/*", "./imports/**/*", "./exports/**/*", "./backups/**/*", "./.env*", "./api/.env*"],
  },
};
export default config;
