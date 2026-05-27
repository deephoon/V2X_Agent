import { ListChecks } from "lucide-react";

interface Props {
  actions: string[];
  highRisk: boolean;
}

export function RecommendedActions({ actions, highRisk }: Props) {
  return (
    <section className="panel">
      <h3 className="panel-title">
        <ListChecks size={14} /> Recommended Actions
      </h3>
      <div className="actions">
        {actions.length === 0 && (
          <div className="action">
            <span className="num">·</span>
            <span>현재 권장 조치가 없습니다.</span>
          </div>
        )}
        {actions.map((a, i) => (
          <div key={i} className={`action ${highRisk && i === 0 ? "is-primary" : ""}`}>
            <span className="num">{i + 1}</span>
            <span>{a}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
