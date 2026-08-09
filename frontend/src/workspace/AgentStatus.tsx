import { useEffect, useState } from "react";

type AgentInfo = {
  name: string;
  provider: string;
  locale: string;
  tools: string[];
  skillCount: number;
};

type Props = {
  projectId: string;
  bootstrap: boolean;
};

export function AgentStatus({ projectId, bootstrap }: Props) {
  const [info, setInfo] = useState<AgentInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/agent/info")
      .then(async (res) => {
        if (!res.ok) throw new Error(await res.text());
        return res.json() as Promise<AgentInfo>;
      })
      .then(setInfo)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="agent-slot">
      {error && <span>에이전트 정보 로드 실패: {error}</span>}
      {info && (
        <span>
          에이전트 <strong>{info.name}</strong> · provider {info.provider} · skills {info.skillCount} · tools{" "}
          {info.tools.length} · project <code>{projectId}</code>
          {bootstrap ? " · bootstrap 대기(Phase 3에서 자동 주입)" : ""}
          {" · "}채팅 UI는 Phase 3(CopilotKit/A2UI)에서 연결됩니다.
        </span>
      )}
      {!info && !error && <span>에이전트 정보 로딩…</span>}
    </div>
  );
}
