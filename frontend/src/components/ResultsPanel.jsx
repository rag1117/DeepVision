export default function ResultsPanel({ previewUrl }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">Results</h2>
          <p className="mt-1 text-sm text-slate-500">Placeholders until a model is connected.</p>
        </div>
        <span className="shrink-0 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-700">
          Awaiting Analysis
        </span>
      </div>

      <div className="mt-5 grid gap-4 sm:grid-cols-2">
        <figure>
          <figcaption className="mb-2 text-sm font-medium text-slate-700">Original image</figcaption>
          <div className="flex h-52 items-center justify-center overflow-hidden rounded-lg border border-slate-200 bg-slate-50">
            {previewUrl ? (
              <img src={previewUrl} alt="Original upload" className="h-full w-full object-contain" />
            ) : (
              <p className="px-4 text-center text-sm text-slate-500">Upload an image to preview it here.</p>
            )}
          </div>
        </figure>

        <figure>
          <figcaption className="mb-2 text-sm font-medium text-slate-700">Defect heatmap</figcaption>
          <div className="flex h-52 items-center justify-center rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4">
            <p className="text-center text-sm text-slate-500">Heatmap placeholder. No defect map has been generated.</p>
          </div>
        </figure>
      </div>

      <div className="mt-5 rounded-lg border border-slate-200 px-4 py-3">
        <p className="text-sm text-slate-500">Anomaly score</p>
        <p className="mt-1 text-2xl font-semibold text-slate-900">—</p>
        <p className="mt-1 text-xs text-slate-500">Placeholder. This image has not been scored.</p>
      </div>
    </section>
  )
}
