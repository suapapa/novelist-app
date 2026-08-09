import type { TreeNode } from "../api";

type Props = {
  node: TreeNode;
  activePath: string | null;
  onOpen: (path: string) => void;
  depth?: number;
};

export function FileTree({ node, activePath, onOpen, depth = 0 }: Props) {
  if (node.type === "file") {
    return (
      <button
        type="button"
        className={`tree-item ${activePath === node.path ? "active" : ""}`}
        onClick={() => onOpen(node.path)}
      >
        {node.name}
      </button>
    );
  }

  const children = node.children ?? [];
  return (
    <div>
      {depth > 0 && node.name && <div className="tree-dir">{node.name}</div>}
      <div className={depth > 0 ? "tree-children" : undefined}>
        {children.map((child) => (
          <FileTree key={child.path} node={child} activePath={activePath} onOpen={onOpen} depth={depth + 1} />
        ))}
      </div>
    </div>
  );
}
