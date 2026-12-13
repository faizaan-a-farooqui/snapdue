import { useCallback, useEffect, useState } from "react";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/react/daygrid";
import timeGridPlugin from "@fullcalendar/react/timegrid";
import listPlugin from "@fullcalendar/react/list";
import breezyThemePlugin from "@fullcalendar/react/themes/breezy";
import { api } from "./api";
import EditPanel from "./EditPanel";
import { TAG_COLORS, type SnapEvent } from "./types";
import "./App.css";
import "@fullcalendar/react/skeleton.css";
import "@fullcalendar/react/themes/breezy/theme.css";
import "@fullcalendar/react/themes/breezy/palettes/indigo.css";

export default function App() {
  const [events, setEvents] = useState<SnapEvent[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setEvents(await api.list());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to load events.");
    }
  }, []);
  useEffect(() => {
    const initialLoad = setTimeout(() => { void refresh(); }, 0);
    const poll = setInterval(() => { void refresh(); }, 10_000); // pick up new captures
    return () => {
      clearTimeout(initialLoad);
      clearInterval(poll);
    };
  }, [refresh]);

  const selected = events.find(e => e.id === selectedId) ?? null;
  const dated = events.filter(e => e.time);
  const undated = events.filter(e => !e.time);
  const tagCounts = events.reduce<Record<string, number>>((counts, event) => {
    counts[event.tag] = (counts[event.tag] ?? 0) + 1;
    return counts;
  }, {});

  return (
    <div className="layout">
      <main>
        <header className="topbar">
          <div>
            <p className="eyebrow">Snapdue workspace</p>
            <h1>Your schedule</h1>
            <p className="subtitle">Everything you captured, in one clear view.</p>
          </div>
          <div className="summary" aria-label="Schedule summary">
            <div><strong>{dated.length}</strong><span>scheduled</span></div>
            <div><strong>{undated.length}</strong><span>to sort</span></div>
          </div>
        </header>

        {error && <p className="error" role="alert">{error}</p>}

        <section className="calendar-card" aria-label="Calendar">
          <div className="card-heading">
            <div>
              <h2>Calendar</h2>
              <p>Click an event to view or edit its details.</p>
            </div>
            <div className="legend" aria-label="Event categories">
              {(["academic", "recreational", "cocurricular", "none"] as const).map(tag => (
                <span key={tag}><i style={{ backgroundColor: TAG_COLORS[tag] }} />{tag === "none" ? "Unsorted" : tag === "cocurricular" ? "Co-curricular" : tag[0].toUpperCase() + tag.slice(1)}{tagCounts[tag] ? ` · ${tagCounts[tag]}` : ""}</span>
              ))}
            </div>
          </div>
          <FullCalendar
            plugins={[dayGridPlugin, timeGridPlugin, listPlugin, breezyThemePlugin]}
            initialView="dayGridMonth"
            headerToolbar={{
              left: "prev,next today",
              center: "title",
              right: "dayGridMonth,timeGridWeek,listMonth",
            }}
            listText="Timeline"
            events={dated.map(e => ({
              id: e.id, title: e.title, start: e.time!,
              backgroundColor: TAG_COLORS[e.tag], borderColor: TAG_COLORS[e.tag],
            }))}
            eventClick={info => setSelectedId(info.event.id)}
          />
        </section>
        {undated.length > 0 && (
          <section className="undated">
            <div className="section-heading"><div><p className="eyebrow">Needs attention</p><h3>No date found</h3></div><span>{undated.length} item{undated.length === 1 ? "" : "s"}</span></div>
            {undated.map(e => (
              <button key={e.id} onClick={() => setSelectedId(e.id)}
                style={{ borderLeft: `4px solid ${TAG_COLORS[e.tag]}` }}>
                <span>{e.title}</span><span className="arrow">→</span>
              </button>
            ))}
          </section>
        )}
      </main>

      {selected && (
        <EditPanel
          key={selected.id}
          event={selected}
          onClose={() => setSelectedId(null)}
          onSave={async (id, patch) => {
            try {
              await api.update(id, patch);
              await refresh();
            } catch (e) {
              setError(e instanceof Error ? e.message : "Unable to save event.");
            }
          }}
          onDelete={async id => {
            try {
              await api.remove(id);
              setSelectedId(null);
              await refresh();
            } catch (e) {
              setError(e instanceof Error ? e.message : "Unable to delete event.");
            }
          }}
        />
      )}
    </div>
  );
}
