import Link from 'next/link'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            Autoform Builder
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            AI-powered Dynamic Form Builder with Document Intelligence
          </p>
          <p className="text-lg text-gray-500 mb-8">
            Extract structured data from documents using OCR + LLMs. Auto-fill forms instantly.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
          <div className="bg-white rounded-lg shadow-lg p-8">
            <h3 className="text-xl font-semibold mb-4">📄 Document Upload</h3>
            <p className="text-gray-600">
              Upload PDFs, images, or documents. Our AI processes them instantly.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-lg p-8">
            <h3 className="text-xl font-semibold mb-4">🤖 AI Extraction</h3>
            <p className="text-gray-600">
              Extract structured JSON using open-source LLMs with Ollama.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-lg p-8">
            <h3 className="text-xl font-semibold mb-4">⚡ Auto-Fill Forms</h3>
            <p className="text-gray-600">
              Create dynamic forms. Let AI match and auto-fill extracted data.
            </p>
          </div>
        </div>

        <div className="text-center space-x-4">
          <Link
            href="/login"
            className="inline-block px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-semibold"
          >
            Login
          </Link>
          <Link
            href="/register"
            className="inline-block px-8 py-3 bg-white text-blue-600 border-2 border-blue-600 rounded-lg hover:bg-blue-50 font-semibold"
          >
            Register
          </Link>
        </div>

        <div className="mt-16 bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-2xl font-bold mb-4">Tech Stack</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div>
              <p className="font-semibold">Frontend</p>
              <p className="text-gray-600 text-sm">Next.js 15</p>
            </div>
            <div>
              <p className="font-semibold">Backend</p>
              <p className="text-gray-600 text-sm">FastAPI</p>
            </div>
            <div>
              <p className="font-semibold">Database</p>
              <p className="text-gray-600 text-sm">PostgreSQL</p>
            </div>
            <div>
              <p className="font-semibold">AI/OCR</p>
              <p className="text-gray-600 text-sm">Ollama + PaddleOCR</p>
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}
