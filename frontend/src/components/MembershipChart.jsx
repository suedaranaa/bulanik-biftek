import { Area, AreaChart, CartesianGrid, Legend, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

const RENKLER = ['#0984e3', '#00b894', '#e17055', '#6c5ce7']

export default function MembershipChart({ baslik, rozet, egriler, kumeler, isaret, isaretAdi, birim = '' }) {
  return (
    <section className="card chart-card">
      <h3>{baslik} <span className="badge">{rozet}</span></h3>
      <div className="chart-body">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={egriler} margin={{ top: 22, right: 12, left: -28, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="x" type="number" domain={['dataMin', 'dataMax']} tick={{ fontSize: 11 }} unit={birim} />
            <YAxis domain={[0, 1]} ticks={[0, 0.5, 1]} tick={{ fontSize: 11 }} />
            <Tooltip labelFormatter={(x) => `${x} ${birim}`} />
            <Legend iconSize={9} wrapperStyle={{ fontSize: 11 }} itemSorter={null} />
            {kumeler.map((k, i) => (
              <Area key={k.id} type="linear" dataKey={k.id} name={k.ad} stroke={RENKLER[i]} strokeWidth={2}
                fill={RENKLER[i]} fillOpacity={0.12} dot={false} isAnimationActive={false} />
            ))}
            {isaret != null && (
              <ReferenceLine x={isaret} stroke="#2d3436" strokeDasharray="4 3"
                label={{ position: 'top', value: isaretAdi, fill: '#2d3436', fontSize: 11 }} />
            )}
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}
