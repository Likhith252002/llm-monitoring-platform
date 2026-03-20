import { Github, Linkedin, Mail } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="bg-gray-800 border-t border-gray-700 px-6 py-3 flex items-center justify-between text-sm">
      <span className="text-gray-500">© 2026 Likhith Thondamanati</span>

      <span className="text-gray-600">LLM Monitoring Platform · Open Source</span>

      <div className="flex items-center gap-4">
        <a
          href="https://github.com/likhiththondamanati"
          target="_blank"
          rel="noopener noreferrer"
          title="GitHub"
          className="text-gray-400 hover:text-white transition-colors"
        >
          <Github size={18} />
        </a>
        <a
          href="https://linkedin.com/in/likhith-thondamanati"
          target="_blank"
          rel="noopener noreferrer"
          title="LinkedIn"
          className="text-gray-400 hover:text-blue-400 transition-colors"
        >
          <Linkedin size={18} />
        </a>
        <a
          href="mailto:thondamanatilikhith0@gmail.com"
          title="Email"
          className="text-gray-400 hover:text-emerald-400 transition-colors"
        >
          <Mail size={18} />
        </a>
      </div>
    </footer>
  )
}
