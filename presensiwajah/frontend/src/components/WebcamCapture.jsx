import { useEffect, useRef, useState } from "react"

export default function WebcamCapture() {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)

  const [firstEmbedding, setFirstEmbedding] = useState(null)
  const [secondEmbedding, setSecondEmbedding] = useState(null)
  const [similarity, setSimilarity] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true }).then((stream) => {
      videoRef.current.srcObject = stream
    })
  }, [])

  const cosineSimilarity = (vecA, vecB) => {
    let dot = 0
    let normA = 0
    let normB = 0

    for (let i = 0; i < vecA.length; i++) {
      dot += vecA[i] * vecB[i]
      normA += vecA[i] * vecA[i]
      normB += vecB[i] * vecB[i]
    }

    return dot / (Math.sqrt(normA) * Math.sqrt(normB))
  }

  const captureEmbedding = async () => {
    setLoading(true)

    const video = videoRef.current
    const canvas = canvasRef.current
    const ctx = canvas.getContext("2d")

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    ctx.drawImage(video, 0, 0)

    return new Promise((resolve) => {
      canvas.toBlob(async (blob) => {
        const formData = new FormData()
        formData.append("file", blob, "capture.jpg")

        const response = await fetch("http://127.0.0.1:8000/extract-embedding", {
          method: "POST",
          body: formData,
        })

        const data = await response.json()
        setLoading(false)
        resolve(data.embedding)
      }, "image/jpeg")
    })
  }

  const saveFirstFace = async () => {
    const embedding = await captureEmbedding()
    setFirstEmbedding(embedding)
    setSimilarity(null)
  }

  const compareSecondFace = async () => {
    const embedding = await captureEmbedding()
    setSecondEmbedding(embedding)

    if (firstEmbedding) {
      const score = cosineSimilarity(firstEmbedding, embedding)
      setSimilarity(score)
    }
  }

  return (
    <div>
      <h1>Face Similarity Test</h1>

      <video ref={videoRef} autoPlay playsInline width="400" />
      <br />

      <button onClick={saveFirstFace}>
        {loading ? "Processing..." : "Save First Face"}
      </button>

      <button onClick={compareSecondFace} style={{ marginLeft: "10px" }}>
        Compare Second Face
      </button>

      <canvas ref={canvasRef} style={{ display: "none" }} />

      {similarity !== null && (
        <div>
          <h2>Similarity Score</h2>
          <p>{similarity.toFixed(4)}</p>
        </div>
      )}
    </div>
  )
}