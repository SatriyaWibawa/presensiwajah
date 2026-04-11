import { useEffect, useRef, useState } from "react"

export default function Attendance() {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)

  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true }).then((stream) => {
      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
    })
  }, [])

  const handleAttendance = async () => {
    setLoading(true)

    const video = videoRef.current
    const canvas = canvasRef.current
    const ctx = canvas.getContext("2d")

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    ctx.drawImage(video, 0, 0)

    canvas.toBlob(async (blob) => {
      const formData = new FormData()
      formData.append("file", blob, "attendance.jpg")

      const response = await fetch("http://127.0.0.1:8000/recognize-face", {
        method: "POST",
        body: formData,
      })

      const data = await response.json()
      setResult(data)
      setLoading(false)
    }, "image/jpeg")
  }

  return (
    <div>
      <h1>Attendance Recognition</h1>

      <video ref={videoRef} autoPlay playsInline width="400" />
      <br />

      <button onClick={handleAttendance}>
        {loading ? "Processing..." : "Take Attendance"}
      </button>

      <canvas ref={canvasRef} style={{ display: "none" }} />

      {result && (
        <div>
            <h2>Recognition Result</h2>
            <p>Name: {result.full_name || "-"}</p>
            <p>Similarity: {result.score ? result.score.toFixed(4) : "-"}</p>
            <p>Status: {result.status || result.error || "NO STATUS"}</p>
        </div>
        )}
    </div>
  )
}