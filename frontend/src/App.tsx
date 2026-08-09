import { useCallback, useEffect, useState } from "react";
import { createProject, listProjects, type Project } from "./api";
import { Landing } from "./pages/Landing";
import { Workspace } from "./workspace/Workspace";

export type OpenTab = {
  id: string;
  title: string;
  bootstrap?: boolean;
};

export default function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [tabs, setTabs] = useState<OpenTab[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refreshProjects = useCallback(async () => {
    const items = await listProjects();
    setProjects(items);
  }, []);

  useEffect(() => {
    refreshProjects()
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [refreshProjects]);

  const openProject = (project: Project, bootstrap = false) => {
    setTabs((prev) => {
      if (prev.some((t) => t.id === project.id)) return prev;
      return [...prev, { id: project.id, title: project.title, bootstrap }];
    });
    setActiveId(project.id);
  };

  const consumeBootstrap = (id: string) => {
    setTabs((prev) => prev.map((t) => (t.id === id ? { ...t, bootstrap: false } : t)));
  };

  const handleCreate = async (title: string) => {
    setError(null);
    const project = await createProject(title);
    await refreshProjects();
    openProject(project, true);
  };

  const handleLoad = (project: Project) => {
    openProject(project, false);
  };

  const closeTab = (id: string) => {
    setTabs((prev) => {
      const next = prev.filter((t) => t.id !== id);
      if (activeId === id) {
        setActiveId(next.at(-1)?.id ?? null);
      }
      return next;
    });
  };

  if (tabs.length === 0 || !activeId) {
    return (
      <div className="app-shell">
        <Landing
          projects={projects}
          loading={loading}
          error={error}
          onCreate={handleCreate}
          onLoad={handleLoad}
        />
      </div>
    );
  }

  return (
    <div className="app-shell">
      <Workspace
        tabs={tabs}
        activeId={activeId}
        onSelect={setActiveId}
        onClose={closeTab}
        onHome={() => {
          setActiveId(null);
          setTabs([]);
        }}
        onOpenExisting={() => undefined}
        onBootstrapConsumed={consumeBootstrap}
        onCreateAnother={async (title: string) => {
          const project = await createProject(title);
          await refreshProjects();
          openProject(project, true);
        }}
      />
    </div>
  );
}
