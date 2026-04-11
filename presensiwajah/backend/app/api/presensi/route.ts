export async function POST(req: Request) {
  const formData = await req.formData()

  const response = await fetch("http://127.0.0.1:8000/extract-embedding", {
    method: "POST",
    body: formData,
  })

  const result = await response.json()

  return Response.json(result)
}