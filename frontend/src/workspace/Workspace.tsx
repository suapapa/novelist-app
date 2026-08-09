import { FormEvent, useEffect, useState } from "react";
import type { OpenTab } from "../App";
import { fetchTree, readFile, writeFile, type TreeNode } from "../api";
import { MarkdownEditor } from "../editor/MarkdownEditor";
import { AgentPanel } from "../chat/AgentPanel";
import { FileTree } from "./FileTree";

type Props = {
  tabs: OpenTab[];
  activeId: string;
  onSelect: (id: string) => void;
  onClose: (id: string) => void;
  onHome: () => void;
  onOpenExisting: () => void;
  onCreateAnother: (title: string) => Promise<void>;
};

export function Workspace({ tabs, activeId, onSelect, onClose, onHome, onCreateAnother }: Props) {
  const active = tabs.find((t) => t.id === activeId) ?? tabs[0];
  const [tree, setTree] = useState<TreeNode | null>(null);
  const [filePath, setFilePath] = useState<string | null>("project.md");
  const [content, setContent] = useState("");
  const [savedContent, setSavedContent] = useState("");
  const [status, setStatus] = useState<string>("");
  const [showNew, setShowNew] = useState(false);
  const [newTitle, setNewTitle] = useState("");

  const dirty = content !== savedContent;

  const reloadTree = async (projectId: string) => {
    const next = await fetchTree(projectId);
    setTree(next);
  };

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        await reloadTree(active.id);
        const initial = "project.md";
        const text = await readFile(active.id, initial);
        if (cancelled) return;
        setFilePath(initial);
        setContent(text);
        setSavedContent(text);
        setStatus(active.bootstrap ? "새 프로젝트 — 에이전트 연결은 다음 단계에서 활성화됩니다." : "열림");
      } catch (err) {
        if (!cancelled) setStatus(err instanceof Error ? err.message : String(err));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [active.id, active.bootstrap]);

  const openFile = async (path: string) => {
    if (dirty && !window.confirm("저장하지 않은 변경이 있습니다. 이동할까요?")) return;
    const text = await readFile(active.id, path);
    setFilePath(path);
    setContent(text);
    setSavedContent(text);
    setStatus("열림");
  };

  const save = async () => {
    if (!filePath) return;
    await writeFile(active.id, filePath, content);
    setSavedContent(content);
    setStatus("저장됨");
    await reloadTree(active.id);
  };

  const submitNew = async (event: FormEvent) => {
    event.preventDefault();
    if (!newTitle.trim()) return;
    await onCreateAnother(newTitle.trim());
    setShowNew(false);
    setNewTitle("");
  };

  return (
    <div className="workspace">
      <div className="tab-bar" role="tablist" aria-label="워크스페이스">
        {tabs.map((tab) => (
          <div key={tab.id} className={`tab ${tab.id === active.id ? "active" : ""}`} role="presentation">
            <button type="button" role="tab" aria-selected={tab.id === active.id} onClick={() => onSelect(tab.id)}>
              {tab.title}
            </button>
            <button type="button" className="tab-close" aria-label={`${tab.title} 닫기`} onClick={() => onClose(tab.id)}>
              ×
            </button>
          </div>
        ))}
        <div className="tab-actions">
          <button type="button" className="btn btn-ghost" onClick={() => setShowNew((v) => !v)}>
            + 새 탭
          </button>
          <button type="button" className="btn btn-ghost" onClick={onHome}>
            홈
          </button>
        </div>
      </div>

      {showNew && (
        <form className="panel" style={{ margin: "0.75rem" }} onSubmit={submitNew}>
          <h2>다른 소설 열기</h2>
          <div className="field">
            <label htmlFor="new-title">제목</label>
            <input id="new-title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} required />
          </div>
          <button type="submit" className="btn btn-primary">
            만들고 탭으로 열기
          </button>
        </form>
      )}

      <div className="workspace-body">
        <aside className="file-tree">
          <h3>Files</h3>
          {tree ? <FileTree node={tree} activePath={filePath} onOpen={openFile} /> : <p>로딩…</p>}
        </aside>
        <section className="editor-pane">
          <div className="editor-toolbar">
            <span className="editor-path">{filePath ?? "파일 없음"}</span>
            <button type="button" className="btn btn-primary" onClick={save} disabled={!dirty || !filePath}>
              저장
            </button>
            <span className={`editor-status ${dirty ? "dirty" : ""}`}>{dirty ? "수정됨" : status}</span>
          </div>
          {filePath ? (
            <div className="editor-host">
              <MarkdownEditor value={content} onChange={setContent} />
            </div>
          ) : (
            <p className="editor-empty">왼쪽에서 파일을 선택하세요.</p>
          )}
        </section>
        <AgentPanel projectId={active.id} projectTitle={active.title} bootstrap={Boolean(active.bootstrap)} />
      </div>
    </div>
  );
}
