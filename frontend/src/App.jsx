import { useState } from 'react'
import InputArea from './components/InputArea'
import ResultCards from './components/ResultCards'
import './App.css'

function App() {
  const [result, setResult] = useState(null)
  const [hint, setHint] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleGenerate = async (text) => {
    if (!text.trim()) {
      setError('\u8bf7\u8f93\u5165\u5185\u5bb9')
      return
    }
    setError('')
    setResult(null)
    setHint('')
    setLoading(true)

    try {
      const controller = new AbortController()
      const timeoutId = setTimeout(() => controller.abort(), 30000)

      const res = await fetch('/api/reflect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
        signal: controller.signal,
      })

      clearTimeout(timeoutId)

      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data.detail || '\u751f\u6210\u5931\u8d25\uff0c\u8bf7\u91cd\u8bd5')
      }

      const data = await res.json()
      if (data.needs_more_emotion) {
        setHint(data.hint || '\u8bf7\u8bd5\u7740\u591a\u5206\u4eab\u4e00\u4e9b\u4f60\u7684\u611f\u53d7')
      } else {
        setResult(data)
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        setError('\u8bf7\u6c42\u8d85\u65f6\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5')
      } else if (err.message === 'Failed to fetch') {
        setError('\u7f51\u7edc\u8fde\u63a5\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u7f51\u7edc')
      } else {
        setError(err.message || '\u751f\u6210\u7ed3\u679c\u5f02\u5e38\uff0c\u8bf7\u91cd\u8bd5')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Mini Reflection Generator</h1>
        <p className="subtitle">{'\u5199\u4e0b\u4f60\u7684\u611f\u53d7\uff0c\u83b7\u5f97\u6e29\u67d4\u7684\u53cd\u7701'}</p>
      </header>
      <InputArea onGenerate={handleGenerate} loading={loading} error={error} />
      {hint && (
        <div className="hint-card">
          <span className="hint-icon">{'\ud83d\udcac'}</span>
          <p className="hint-text">{hint}</p>
        </div>
      )}
      {result && <ResultCards result={result} />}
    </div>
  )
}

export default App