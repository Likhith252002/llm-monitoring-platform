import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'

export async function exportDashboardToPDF() {
  const hideEls = document.querySelectorAll('[data-export-hide]')
  hideEls.forEach(el => (el.style.visibility = 'hidden'))

  const dashboard = document.getElementById('dashboard-container')

  try {
    const canvas = await html2canvas(dashboard, {
      backgroundColor: '#111827',
      scale: 2,
      logging: false,
      useCORS: true,
    })

    const imgData = canvas.toDataURL('image/png')
    const pdf = new jsPDF({
      orientation: 'landscape',
      unit: 'px',
      format: [canvas.width / 2, canvas.height / 2],
    })

    pdf.addImage(imgData, 'PNG', 0, 0, canvas.width / 2, canvas.height / 2)

    const date = new Date().toISOString().split('T')[0]
    pdf.save(`llm-monitoring-dashboard-${date}.pdf`)
    return true
  } catch (error) {
    console.error('Export failed:', error)
    return false
  } finally {
    hideEls.forEach(el => (el.style.visibility = ''))
  }
}

export function generateShareableLink() {
  const params = new URLSearchParams(window.location.search)
  params.set('date', new Date().toISOString().split('T')[0])
  return `${window.location.origin}${window.location.pathname}?${params.toString()}`
}
