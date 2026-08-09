import { FormEvent, useState } from "react";
import type { Project } from "../api";

type Props = {
  projects: Project[];
  loading: boolean;
  error: string | null;
  onCreate: (title: string) => Promise<void>;
  onLoad: (project: Project) => void;
};

export function Landing({ projects, loading, error, onCreate, onLoad }: Props) {
  const [mode, setMode] = useState<"idle" | "new" | "load">("idle");
  const [title, setTitle] = useState("");
  const [busy, setBusy] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const submitNew = async (event: FormEvent) => {
    event.preventDefault();
    if (!title.trim()) return;
    setBusy(true);
    setLocalError(null);
    try {
      await onCreate(title.trim());
    } catch (err) {
      setLocalError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="landing">
      <div className="landing-stage">
        <p className="brand">novelist-app</p>
        <p className="tagline">브라우저에서 소설 워크스페이스를 열고, 에이전트와 함께 이야기를 쌓아 가세요.</p>
        <div className="cta-row">
          <button type="button" className="btn btn-primary" onClick={() => setMode("new")}>
            새로 시작하기
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => setMode("load")}>
            불러오기
          </button>
        </div>

        {mode === "new" && (
          <form className="panel" onSubmit={submitNew}>
            <h2>새 소설</h2>
            <div className="field">
              <label htmlFor="title">제목</label>
              <input
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="예: 바다의 서재"
                autoFocus
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={busy}>
              {busy ? "만드는 중…" : "워크스페이스 만들기"}
            </button>
          </form>
        )}

        {mode === "load" && (
          <section className="panel">
            <h2>저장된 프로젝트</h2>
            {loading && <p>불러오는 중…</p>}
            {!loading && projects.length === 0 && <p>아직 `ws/` 에 프로젝트가 없습니다.</p>}
            <ul className="project-list">
              {projects.map((project) => (
                <li key={project.id}>
                  <button type="button" onClick={() => onLoad(project)}>
                    <span className="title">{project.title}</span>
                    <span className="meta">{project.id}</span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}

        {(error || localError) && <p className="error">{localError || error}</p>}
      </div>
    </main>
  );
}
