import { useState } from 'react'
import { formatDay } from '../../utils/format'

const SERIES = [
  ['cloud', 'Internet'],
  ['local', 'Local model'],
  ['template', 'Template'],
]
const HEIGHT = 180

/** A round number at or above the largest day, so the axis has whole steps. */
function axisMax(largest) {
  if (largest <= 4) return 4
  const step = 10 ** Math.floor(Math.log10(largest))
  return [1, 2, 4, 5, 8, 10].map((n) => n * step).find((n) => n >= largest)
}

/** Finished drafts and answers per day, stacked by who wrote them. */
export default function DailyChart({ days }) {
  const [active, setActive] = useState(null)
  const [asTable, setAsTable] = useState(false)
  const total = (day) => SERIES.reduce((sum, [key]) => sum + day[key], 0)
  const max = axisMax(Math.max(...days.map(total)))
  const labelEvery = Math.ceil(days.length / 7)
  const day = active === null ? null : days[active]

  return (
    <section className="admin-block" aria-labelledby="daily-title">
      <div className="block-head">
        <h2 id="daily-title">Drafts and answers per day</h2>
        <button type="button" className="btn-link" onClick={() => setAsTable(!asTable)}>
          {asTable ? 'Show chart' : 'Show table'}
        </button>
      </div>
      <ul className="legend">
        {SERIES.map(([key, name]) => <li key={key}><i className={`swatch is-${key}`} />{name}</li>)}
      </ul>

      {asTable ? (
        <div className="table-scroll">
          <table className="admin-table is-numeric">
            <thead><tr><th scope="col">Day</th>{SERIES.map(([key, name]) => <th key={key} scope="col">{name}</th>)}</tr></thead>
            <tbody>
              {[...days].reverse().map((d) => (
                <tr key={d.date}><th scope="row">{formatDay(d.date)}</th>{SERIES.map(([key]) => <td key={key}>{d[key]}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="chart" onMouseLeave={() => setActive(null)}>
          <div className="chart-plot" style={{ height: HEIGHT }}>
            {[1, 0.5, 0].map((part) => (
              <div key={part} className="chart-line" style={{ bottom: `${part * 100}%` }}><span>{max * part}</span></div>
            ))}
            <div className="chart-columns">
              {days.map((d, index) => (
                <button
                  key={d.date}
                  type="button"
                  className="chart-column"
                  onMouseEnter={() => setActive(index)}
                  onFocus={() => setActive(index)}
                  onBlur={() => setActive(null)}
                  aria-label={`${formatDay(d.date)}: ${SERIES.map(([key, name]) => `${name} ${d[key]}`).join(', ')}`}
                >
                  <span className="chart-stack">
                    {SERIES.filter(([key]) => d[key] > 0).map(([key]) => (
                      <i key={key} className={`is-${key}`} style={{ height: (d[key] / max) * HEIGHT }} />
                    ))}
                  </span>
                </button>
              ))}
            </div>
            {day && (
              <div
                className="chart-tip"
                role="presentation"
                style={{ [active < days.length / 2 ? 'left' : 'right']: `${((active < days.length / 2 ? active + 1 : days.length - active) / days.length) * 100}%` }}
              >
                <b>{formatDay(day.date)}</b>
                {SERIES.map(([key, name]) => (
                  <span key={key}><i className={`key is-${key}`} /><strong>{day[key]}</strong> {name}</span>
                ))}
              </div>
            )}
          </div>
          <div className="chart-days">
            {days.map((d, index) => <span key={d.date}>{(days.length - 1 - index) % labelEvery === 0 ? formatDay(d.date) : ''}</span>)}
          </div>
        </div>
      )}
      {days.every((d) => total(d) === 0) && <p className="quiet">Nothing was written in this period yet.</p>}
    </section>
  )
}
