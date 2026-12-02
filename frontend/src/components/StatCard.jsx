export default function StatCard({ label, value }) {
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-2 text-3xl font-semibold tracking-tight text-slate-900">{value}</p>
      <p className="mt-3 text-xs font-medium uppercase tracking-wide text-blue-700">Demo data</p>
    </article>
  )
}
