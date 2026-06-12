import { useState } from 'react'
import './InputArea.css'

function InputArea({ onGenerate, loading, error }) {
  const [text, setText] = useState('')

  const handleSubmit = () => {
    if (loading) return
    onGenerate(text)
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && e.ctrlKey && !loading) {
      onGenerate(text)
    }
  }

  return (
    <div className="input-area">
      <textarea
        className="input-textarea"
        placeholder={'\u5199\u4e0b\u4f60\u4eca\u5929\u7684\u611f\u53d7\u6216\u65e5\u8bb0...'}
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={loading}
        maxLength={2000}
      />
      <div className="input-footer">
        <span className="char-count">{text.length}/2000</span>
        <button
          className="generate-btn"
          onClick={handleSubmit}
          disabled={loading || !text.trim()}
        >
          {loading ? (
            <span className="loading-spinner">
              <span className="spinner"></span>
              {'\u751f\u6210\u4e2d...'}
            </span>
          ) : (
            'Generate'
          )}
        </button>
      </div>
      {error && <p className="error-msg">{error}</p>}
    </div>
  )
}

export default InputArea