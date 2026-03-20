import { useState } from 'react'
import Navigation from './components/Navigation'
import CostDashboard from './components/CostDashboard'
import PerformancePanel from './components/PerformancePanel'
import Footer from './components/Footer'
import { Activity, Download, Github } from 'lucide-react'
import { exportDashboardToPDF } from './utils/exportDashboard'

export default function App() {
  const [activeTab, setActiveTab] = useState('cost')
  const [exporting, setExporting] = useState(false)

  const handleExport = async () => {
    setExporting(true)
    await exportDashboardToPDF()
    setExporting(false)
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col">
      {/* Header */}
      <header className="h-16 bg-gray-800 border-b border-gray-700 px-6 flex items-center justify-between shrink-0">
        {/* Left — brand */}
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-600 rounded-lg">
            <Activity size={20} className="text-white" />
          </div>
          <div>
            <h1 className="font-bold text-base leading-tight">LLM Monitoring Platform</h1>
            <p className="text-gray-400 text-xs">Cost &amp; Quality Dashboard</p>
          </div>
        </div>

        {/* Center — live indicator */}
        <div className="flex items-center gap-2 text-sm">
          <div className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
          <span className="text-gray-400">Live · refreshes every 30s</span>
        </div>

        {/* Right — export + attribution */}
        <div className="flex items-center gap-4">
          <button
            onClick={handleExport}
            disabled={exporting}
            data-export-hide="true"
            className="flex items-center gap-2 px-3 py-1.5 bg-blue-600 hover:bg-blue-500
                       rounded-lg transition-colors text-sm font-medium disabled:opacity-50"
          >
            <Download size={15} className={exporting ? 'animate-bounce' : ''} />
            {exporting ? 'Exporting…' : 'Export PDF'}
          </button>

          <div className="flex items-center gap-2 text-sm text-gray-400">
            <span>Built by</span>
            <a
              href="https://github.com/likhiththondamanati"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-white hover:text-blue-400 transition-colors font-medium"
            >
              Likhith Thondamanati
              <Github size={15} />
            </a>
          </div>
        </div>
      </header>

      <Navigation activeTab={activeTab} onTabChange={setActiveTab} />

      <main id="dashboard-container" className="flex-1 overflow-auto">
        {activeTab === 'cost'        && <CostDashboard />}
        {activeTab === 'performance' && <PerformancePanel />}
      </main>

      <Footer />
    </div>
  )
}
