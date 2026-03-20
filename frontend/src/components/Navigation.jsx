import { DollarSign, Zap } from 'lucide-react'

const tabs = [
  { id: 'cost',        label: 'Cost',        icon: DollarSign },
  { id: 'performance', label: 'Performance', icon: Zap },
]

export default function Navigation({ activeTab, onTabChange }) {
  return (
    <nav className="bg-gray-800 border-b border-gray-700 px-6 shrink-0">
      <div className="flex items-center">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => onTabChange(id)}
            className={`flex items-center gap-2 px-6 py-3 text-sm font-medium border-b-2 transition-all
              ${activeTab === id
                ? 'border-blue-500 text-white'
                : 'border-transparent text-gray-400 hover:text-white hover:bg-gray-700/50'
              }`}
          >
            <Icon size={16} />
            {label}
          </button>
        ))}
      </div>
    </nav>
  )
}
