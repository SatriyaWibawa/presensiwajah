import { useEffect, useRef, useState } from "react"

export default function RegisterFace() {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)

  const [name, setName] = useState("")
  const [message, setMessage] = useState("")
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true }).then((stream) => {
      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
    })
  }, [])

  const handleRegister = async () => {
    if (!name.trim()) {
      setMessage("Nama wajib diisi")
      return
    }

    setLoading(true)
    setMessage("")

    const video = videoRef.current
    const canvas = canvasRef.current
    const ctx = canvas.getContext("2d")

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    ctx.drawImage(video, 0, 0)

    canvas.toBlob(async (blob) => {
      const formData = new FormData()
      formData.append("file", blob, "register.jpg")

      try {
        const response = await fetch(
          `http://127.0.0.1:8000/register-face?name=${encodeURIComponent(name)}`,
          {
            method: "POST",
            body: formData,
          }
        )

        const data = await response.json()
        setMessage(data.message || data.error || "Unknown response")
      } catch (error) {
        setMessage("Gagal terhubung ke backend")
        console.error(error)
      } finally {
        setLoading(false)
      }
    }, "image/jpeg")
  }

  return (
    <div>
      <h1>Register User Face</h1>

      <input
        type="text"
        placeholder="Masukkan nama"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />

      <br />
      <br />

      <video ref={videoRef} autoPlay playsInline width="400" />
      <br />

      <button onClick={handleRegister}>
        {loading ? "Registering..." : "Register Face"}
      </button>

      <canvas ref={canvasRef} style={{ display: "none" }} />

      {message && <p>{message}</p>}
    </div>
  )
}