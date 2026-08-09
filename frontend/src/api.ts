export type Project = {
  id: string;
  title: string;
  path: string;
  updatedAt: string | null;
};

export type TreeNode = {
  name: string;
  path: string;
  type: "file" | "directory";
  children?: TreeNode[];
};

const jsonHeaders = { "Content-Type": "application/json" };

async function parse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || res.statusText);
  }
  return res.json() as Promise<T>;
}

export async function listProjects(): Promise<Project[]> {
  const data = await parse<{ projects: Project[] }>(await fetch("/api/projects"));
  return data.projects;
}

export async function createProject(title: string, language?: string): Promise<Project & { bootstrap?: boolean }> {
  return parse(
    await fetch("/api/projects", {
      method: "POST",
      headers: jsonHeaders,
      body: JSON.stringify({ title, language }),
    }),
  );
}

export async function fetchTree(projectId: string): Promise<TreeNode> {
  const data = await parse<{ tree: TreeNode }>(await fetch(`/api/projects/${projectId}/tree`));
  return data.tree;
}

export async function readFile(projectId: string, path: string): Promise<string> {
  const data = await parse<{ content: string }>(
    await fetch(`/api/projects/${projectId}/files/${encodeURI(path)}`),
  );
  return data.content;
}

export async function writeFile(projectId: string, path: string, content: string): Promise<void> {
  await parse(
    await fetch(`/api/projects/${projectId}/files/${encodeURI(path)}`, {
      method: "PUT",
      headers: jsonHeaders,
      body: JSON.stringify({ content }),
    }),
  );
}
