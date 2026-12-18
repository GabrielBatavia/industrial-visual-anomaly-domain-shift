import { Link } from "react-router-dom";
export type EvidenceKind =
  "conceptual" | "reconstructed" | "measured" | "exploratory";
export function EvidenceLabel({ kind }: { kind: EvidenceKind }) {
  return (
    <span className={"ex-evidence ex-" + kind}>
      {
        {
          conceptual: "Conceptual explanation",
          reconstructed: "Reconstructed visualization",
          measured: "Actual saved evidence",
          exploratory: "Exploratory rethresholding",
        }[kind]
      }
    </span>
  );
}
export function SourceLink({
  path,
  label = "Read implementation / evidence",
}: {
  path: string;
  label?: string;
}) {
  return (
    <Link to={"/archives?root=casting_active&path=" + encodeURIComponent(path)}>
      {label}
    </Link>
  );
}
export function InterpretationPanel({
  children,
  limits,
}: {
  children: React.ReactNode;
  limits: React.ReactNode;
}) {
  return (
    <aside className="ex-interpretation">
      <h3>Explain this result</h3>
      <div>{children}</div>
      <h4>What this does not establish</h4>
      <div>{limits}</div>
    </aside>
  );
}
