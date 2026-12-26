import { useEffect, useRef, useState } from "react";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { useView, type View } from "./lib/hooks";
import { RECOMMENDED, report } from "./lib/report";
import { DriversView } from "./views/DriversView";
import { EvidenceView } from "./views/EvidenceView";
import { FilterView } from "./views/FilterView";
import { MethodView } from "./views/MethodView";
import { PersonView } from "./views/PersonView";

const TABS: { view: View; label: string }[] = [
  { view: "filter", label: "The filter" },
  { view: "person", label: "Try a person" },
  { view: "drivers", label: "What drives it" },
  { view: "evidence", label: "How good it is" },
  { view: "method", label: "Method and limits" },
];

export function App() {
  const [view, go] = useView();
  // Shared, so a cut-off chosen on the filter also applies to the person.
  const [cut, setCut] = useState(RECOMMENDED);
  const main = useRef<HTMLElement>(null);
  const tabs = useRef<HTMLElement>(null);
  const first = useRef(true);

  useEffect(() => {
    document.title = `${TABS.find((t) => t.view === view)?.label} | CKD Explainable AI`;
    // On narrow screens the tabs scroll sideways: keep the current one in sight.
    const current = tabs.current?.querySelector<HTMLElement>("[aria-current]");
    if (current) tabs.current!.scrollLeft = current.offsetLeft - 24;
    if (first.current) {
      first.current = false;
      return;
    }
    main.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }, [view]);

  return (
    <>
      <a
        className="skip"
        href="#main"
        onClick={(event) => {
          event.preventDefault(); // the address holds the view
          main.current?.focus();
        }}
      >
        Skip to the content
      </a>
      <header className="top">
        <div className="brand">CKD Explainable AI</div>
        <nav ref={tabs} className="tabs" aria-label="Views">
          {TABS.map((tab) => (
            <button
              key={tab.view}
              type="button"
              aria-current={tab.view === view ? "page" : undefined}
              onClick={() => go(tab.view)}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </header>
      <main id="main" ref={main} tabIndex={-1}>
        {/* Stays in place while hidden, so answers survive a look at another view. */}
        <ErrorBoundary>
          <div hidden={view !== "person"}>
            <PersonView cut={cut} />
          </div>
        </ErrorBoundary>
        {/* One boundary per view: a failure in one leaves the others usable. */}
        <ErrorBoundary key={view}>
          {view === "filter" && <FilterView cut={cut} onCut={setCut} />}
          {view === "drivers" && <DriversView />}
          {view === "evidence" && <EvidenceView />}
          {view === "method" && <MethodView />}
        </ErrorBoundary>
      </main>
      <footer className="foot">
        <p>
          A research and teaching project on public CDC data. It does not diagnose anyone and must
          not guide care. Model version {report.version}, trained {report.generated}.
        </p>
      </footer>
    </>
  );
}
