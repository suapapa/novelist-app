import { useFrontendTool } from "@copilotkit/react-core";
import { useWorkspaceSync } from "../workspace/sync";

/** Frontend tools the agent can call to keep the editor/tree in sync. */
export function WorkspaceFrontendTools() {
  const { requestTreeRefresh, setOpenPathFromAgent, openPath, projectId } = useWorkspaceSync();

  useFrontendTool({
    name: "refresh_workspace_ui",
    description: "Refresh the file tree after writing story sources.",
    parameters: [
      {
        name: "reason",
        type: "string",
        description: "Why refresh is needed",
        required: false,
      },
    ],
    handler: async () => {
      requestTreeRefresh();
      return { ok: true, projectId };
    },
  });

  useFrontendTool({
    name: "open_workspace_file",
    description: "Open a project-relative Markdown file in the editor pane.",
    parameters: [
      {
        name: "path",
        type: "string",
        description: "Relative path e.g. characters/char-hero.md",
        required: true,
      },
    ],
    handler: async ({ path }) => {
      setOpenPathFromAgent(String(path));
      return { ok: true, path, previous: openPath };
    },
  });

  return null;
}
