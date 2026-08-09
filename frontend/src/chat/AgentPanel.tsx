import { useEffect, useRef } from "react";
import { CopilotKit, useCopilotChat, useCopilotReadable } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import { basicCatalog } from "@copilotkit/a2ui-renderer";
import "@copilotkit/react-ui/styles.css";

type Props = {
  projectId: string;
  projectTitle: string;
  bootstrap: boolean;
};

function BootstrapOnce({ enabled, projectId }: { enabled: boolean; projectId: string }) {
  const started = useRef(false);
  const { appendMessage, isLoading } = useCopilotChat();

  useCopilotReadable({
    description: "Active novelist workspace",
    value: {
      projectId,
      note: "Pass this projectId to every skill/workspace tool call.",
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
      await appendMessage({
        id: `bootstrap-${projectId}`,
        role: "user",
        content: data.prompt,
      } as unknown as Parameters<typeof appendMessage>[0]);
    })().catch(() => {
      started.current = false;
    });
    return () => {
      cancelled = true;
    };
  }, [enabled, projectId, appendMessage, isLoading]);

  return null;
}

export function AgentPanel({ projectId, projectTitle, bootstrap }: Props) {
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
        properties={{ projectId }}
      >
        <BootstrapOnce enabled={bootstrap} projectId={projectId} />
        <CopilotChat
          labels={{
            title: "novelist-app",
            initial: "이야기를 어떻게 이어갈지 함께 정해 봐요.",
          }}
        />
      </CopilotKit>
    </div>
  );
}
