import { useEffect, useRef, useState } from "react";
import {
  CopilotKit,
  useCoAgent,
  useCopilotChat,
  useCopilotReadable,
} from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import { basicCatalog } from "@copilotkit/a2ui-renderer";
import "@copilotkit/react-ui/styles.css";
import { WorkspaceFrontendTools } from "./WorkspaceFrontendTools";

type Props = {
  projectId: string;
  projectTitle: string;
  bootstrap: boolean;
  openPath: string | null;
  onBootstrapConsumed: () => void;
};

type AgentWorkspaceState = {
  projectId: string;
  openPath: string | null;
};

/** Keep AG-UI session state aligned with the open workspace tab. */
function ProjectStateBridge({ projectId, openPath }: { projectId: string; openPath: string | null }) {
  const [state, setState] = useState<AgentWorkspaceState>({ projectId, openPath });
  useEffect(() => {
    setState({ projectId, openPath });
  }, [projectId, openPath]);
  useCoAgent<AgentWorkspaceState>({
    name: "novelist",
    state,
    setState,
  });
  return null;
}

function BootstrapOnce({
  enabled,
  projectId,
  onBootstrapConsumed,
}: {
  enabled: boolean;
  projectId: string;
  onBootstrapConsumed: () => void;
}) {
  const started = useRef(false);
  const { appendMessage, isLoading } = useCopilotChat();

  useCopilotReadable({
    description: "Active novelist workspace",
    value: {
      projectId,
      workspaceStatus: "already_scaffolded_under_ws",
      note:
        "Pass this projectId to every skill/workspace tool call. " +
        "Do not call create_novel_project or restart from project creation. " +
        "After writes, call refresh_workspace_ui and open_workspace_file. " +
        "Never invent a UUID; project ids are ws/ folder names.",
    },
  });

  useEffect(() => {
    if (!enabled || started.current || isLoading) return;
    started.current = true;
    let cancelled = false;
    (async () => {
      const res = await fetch("/api/agent/bootstrap-prompt");
      const data = (await res.json()) as { prompt: string };
      if (cancelled) return;
      const prompt =
        `${data.prompt}\n\n` +
        `Active projectId: \`${projectId}\`. ` +
        `Use this projectId for every tool call. Do not create another project.`;
      await appendMessage({
        id: `bootstrap-${projectId}`,
        role: "user",
        content: prompt,
      } as unknown as Parameters<typeof appendMessage>[0]);
      onBootstrapConsumed();
    })().catch(() => {
      started.current = false;
    });
    return () => {
      cancelled = true;
    };
  }, [enabled, projectId, appendMessage, isLoading, onBootstrapConsumed]);

  return null;
}

export function AgentPanel({
  projectId,
  projectTitle,
  bootstrap,
  openPath,
  onBootstrapConsumed,
}: Props) {
  return (
    <div className="agent-panel">
      <div className="agent-panel-header">
        <span>에이전트</span>
        <code>{projectTitle}</code>
      </div>
      <CopilotKit
        key={projectId}
        runtimeUrl="/api/copilotkit"
        agent="novelist"
        a2ui={{ catalog: basicCatalog }}
        properties={{ projectId, openPath }}
      >
        <ProjectStateBridge projectId={projectId} openPath={openPath} />
        <WorkspaceFrontendTools />
        <BootstrapOnce
          enabled={bootstrap}
          projectId={projectId}
          onBootstrapConsumed={onBootstrapConsumed}
        />
        <CopilotChat
          labels={{
            title: "novelist-app",
            initial: bootstrap
              ? "이 워크스페이스는 이미 준비됐어요. premise·장르·제약부터 같이 잡아 볼까요?"
              : "이 소설 워크스페이스에서 다음에 손볼 부분을 같이 정해 봐요.",
          }}
        />
      </CopilotKit>
    </div>
  );
}
