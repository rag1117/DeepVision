import { useEffect, useState } from 'react'
import ImageUpload from './components/ImageUpload'
import ResultsPanel from './components/ResultsPanel'
import Sidebar from './components/Sidebar'
import StatCard from './components/StatCard'
import TopNav from './components/TopNav'

const DEMO_STATS = [
  { label: 'Total Inspections', value: '128' },
  { label: 'Defective Products', value: '17' },
  { label: 'Normal Products', value: '111' },
  { label: 'Detection Accuracy', value: '96.4%' },
]

const PAGE_COPY = {
  dashboard: {
    title: 'Dashboard',
    subtitle: 'Welcome back. Review the Bottle inspection demo.',
  },
  inspection: {
    title: 'Inspection',
    subtitle: 'Upload a product image. Analysis is not connected yet.',
  },
  history: {
    title: 'History',
    subtitle: 'Saved inspections will appear here in a later milestone.',
  },
  settings: {
    title: 'Settings',
    subtitle: 'Project preferences are not available yet.',
  },
}

const ALLOWED_EXTENSIONS = ['png', 'jpg', 'jpeg']

export default function App() {
  const [page, setPage] = useState('dashboard')
  const [menuOpen, setMenuOpen] = useState(false)
  const [previewUrl, setPreviewUrl] = useState('')
  const [fileName, setFileName] = useState('')
  const [error, setError] = useState('')
  const [note, setNote] = useState('')

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  function selectImage(file) {
    const extension = file.name.split('.').pop()?.toLowerCase() ?? ''
    if (!ALLOWED_EXTENSIONS.includes(extension)) {
      setError('Use a PNG, JPG, or JPEG image.')
      return
    }

    setPreviewUrl(URL.createObjectURL(file))
    setFileName(file.name)
    setError('')
    setNote('')
  }

  function analyzeImage() {
    if (!previewUrl) return
    setNote('Analysis is not connected yet. The score and heatmap stay placeholders.')
  }

  const copy = PAGE_COPY[page]
  const showInspection = page === 'dashboard' || page === 'inspection'

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <Sidebar
        activePage={page}
        isOpen={menuOpen}
        onNavigate={(nextPage) => {
          setPage(nextPage)
          setMenuOpen(false)
        }}
        onClose={() => setMenuOpen(false)}
      />

      <div className="md:pl-64">
        <TopNav title={copy.title} subtitle={copy.subtitle} onMenuClick={() => setMenuOpen(true)} />

        <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-6 sm:px-6">
          {page === 'dashboard' && (
            <section>
              <div className="mb-4">
                <h2 className="text-lg font-semibold text-slate-900">Overview</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Demo data only. These figures are not model results.
                </p>
              </div>
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {DEMO_STATS.map((stat) => (
                  <StatCard key={stat.label} label={stat.label} value={stat.value} />
                ))}
              </div>
            </section>
          )}

          {showInspection && (
            <div className="grid gap-6 xl:grid-cols-2">
              <ImageUpload
                previewUrl={previewUrl}
                fileName={fileName}
                error={error}
                note={note}
                onFile={selectImage}
                onAnalyze={analyzeImage}
              />
              <ResultsPanel previewUrl={previewUrl} />
            </div>
          )}

          {page === 'history' && (
            <InfoCard
              title="No inspection history"
              body="This demo does not save uploads or results."
            />
          )}

          {page === 'settings' && (
            <InfoCard
              title="Settings are not set up"
              body="Accounts, model connection, and storage will be added in later milestones."
            />
          )}
        </main>
      </div>
    </div>
  )
}

function InfoCard({ title, body }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6">
      <h2 className="text-lg font-semibold text-slate-900">{title}</h2>
      <p className="mt-2 max-w-xl text-sm text-slate-500">{body}</p>
    </section>
  )
}
