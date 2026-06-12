import './ResultCards.css'

const CARD_CONFIG = [
  { key: 'summary', title: 'Summary', icon: '\ud83d\udccb' },
  { key: 'key_emotion', title: 'Key Emotion', icon: '\ud83d\udca1' },
  { key: 'gentle_next_step', title: 'Gentle Next Step', icon: '\ud83c\udf38' },
]

function ResultCards({ result }) {
  return (
    <div className="result-cards">
      {CARD_CONFIG.map(({ key, title, icon }) => (
        <div className="result-card" key={key}>
          <div className="card-header">
            <span className="card-icon">{icon}</span>
            <h3 className="card-title">{title}</h3>
          </div>
          <p className="card-content">{result[key]}</p>
        </div>
      ))}
    </div>
  )
}

export default ResultCards