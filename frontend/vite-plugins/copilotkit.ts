import type { Connect, Plugin } from "vite";
import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNodeHttpEndpoint,
} from "@copilotkit/runtime";
import { HttpAgent } from "@ag-ui/client";

const AGUI_URL = process.env.NOVELIST_AGUI_URL ?? "http://127.0.0.1:8000/api/agui";

function createHandler() {
  const runtime = new CopilotRuntime({
    agents: {
      novelist: new HttpAgent({ url: AGUI_URL }),
    },
    a2ui: { injectA2UITool: true },
  });
  return copilotRuntimeNodeHttpEndpoint({
    runtime,
    serviceAdapter: new ExperimentalEmptyAdapter(),
    endpoint: "/api/copilotkit",
  });
}

/**
 * Vite middleware hosting CopilotRuntime → Python AG-UI (/api/agui).
 *
 * Important: do not mount with `use("/api/copilotkit", …)` — Connect strips the
 * prefix so Hono (basePath=/api/copilotkit) would see `/info` and 404.
 */
export function copilotKitPlugin(): Plugin {
  return {
    name: "novelist-copilotkit",
    configureServer(server) {
      const handle = createHandler();
      server.middlewares.use(((req, res, next) => {
        const url = req.url ?? "";
        if (!url.startsWith("/api/copilotkit")) {
          next();
          return;
        }
        Promise.resolve(handle(req as Connect.IncomingMessage, res))
          .then(() => undefined)
          .catch(next);
      }) as Connect.NextHandleFunction);
    },
  };
}
