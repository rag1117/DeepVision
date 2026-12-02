import { useState } from 'react'

export default function ImageUpload({ previewUrl, fileName, error, note, onFile, onAnalyze }) {
  const [isDragging, setIsDragging] = useState(false)

  function takeFile(fileList) {
    const file = fileList?.[0]
    if (file) onFile(file)
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <h2 className="text-lg font-semibold text-slate-900">Image inspection</h2>
      <p className="mt-1 text-sm text-slate-500">Upload one Bottle image. PNG, JPG, and JPEG are accepted.</p>

      <label
        className={`mt-5 flex min-h-72 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-8 text-center ${
          isDragging ? 'border-blue-700 bg-blue-50' : 'border-slate-300 bg-slate-50'
        }`}
        onDragOver={(event) => {
          event.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(event) => {
          event.preventDefault()
          setIsDragging(false)
          takeFile(event.dataTransfer.files)
        }}
      >
        <input
          type="file"
          accept=".png,.jpg,.jpeg,image/png,image/jpeg"
          className="sr-only"
          onChange={(event) => {
            takeFile(event.target.files)
            event.target.value = ''
          }}
        />

        {previewUrl ? (
          <img src={previewUrl} alt="Selected product" className="max-h-56 rounded-lg object-contain" />
        ) : (
          <>
            <span className="text-sm font-medium text-slate-800">Drag and drop an image here</span>
            <span className="mt-1 text-sm text-slate-500">or click to browse</span>
          </>
        )}
      </label>

      {fileName && <p className="mt-3 text-sm text-slate-600">Selected file: {fileName}</p>}
      {error && <p className="mt-3 text-sm text-red-700">{error}</p>}

      <button
        type="button"
        disabled={!previewUrl}
        onClick={onAnalyze}
        className="mt-5 inline-flex h-11 items-center justify-center rounded-lg bg-blue-700 px-5 text-sm font-semibold text-white hover:bg-blue-800 disabled:cursor-not-allowed disabled:bg-slate-300"
      >
        Analyze Image
      </button>
      {note && <p className="mt-3 text-sm text-slate-600">{note}</p>}
    </section>
  )
}
