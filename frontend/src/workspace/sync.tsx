import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

type WorkspaceSync = {
  projectId: string;
  openPath: string | null;
  requestTreeRefresh: () => void;
  treeVersion: number;
  setOpenPathFromAgent: (path: string) => void;
  pendingOpenPath: string | null;
  clearPendingOpenPath: () => void;
};

const Ctx = createContext<WorkspaceSync | null>(null);

export function WorkspaceSyncProvider({
  projectId,
  openPath,
  children,
}: {
  projectId: string;
  openPath: string | null;
  children: ReactNode;
}) {
  const [treeVersion, setTreeVersion] = useState(0);
  const [pendingOpenPath, setPendingOpenPath] = useState<string | null>(null);

  const requestTreeRefresh = useCallback(() => {
    setTreeVersion((v) => v + 1);
  }, []);

  const setOpenPathFromAgent = useCallback((path: string) => {
    setPendingOpenPath(path);
    setTreeVersion((v) => v + 1);
  }, []);

  const clearPendingOpenPath = useCallback(() => setPendingOpenPath(null), []);

  const value = useMemo(
    () => ({
      projectId,
      openPath,
      requestTreeRefresh,
      treeVersion,
      setOpenPathFromAgent,
      pendingOpenPath,
      clearPendingOpenPath,
    }),
    [
      projectId,
      openPath,
      requestTreeRefresh,
      treeVersion,
      setOpenPathFromAgent,
      pendingOpenPath,
      clearPendingOpenPath,
    ],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useWorkspaceSync() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("WorkspaceSyncProvider missing");
  return ctx;
}
