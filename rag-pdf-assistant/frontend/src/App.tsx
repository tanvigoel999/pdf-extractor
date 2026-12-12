
import { useState } from "react";
import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Define message type
interface Message {
  role: "user" | "assistant";
  content: string;
}

// Define upload API response
interface UploadResponse {
  filename: string;
  total_chunks?: number;
  stored_chunks?: number;
  message?: string;
}

// Define question API response
interface QuestionResponse {
  question: string;
  answer: string;
}

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [uploaded, setUploaded] = useState<boolean>(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [uploading, setUploading] = useState<boolean>(false);
  const [error, setError] = useState<string>("");

  // Upload PDF
  const handleUpload = async (): Promise<void> => {
    if (!file) {
      setError("Please select a PDF first.");
      return;
    }

    setUploading(true);
    setError("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/upload-pdf`, {
        method: "POST",
        body: formData,
      });

      const data: UploadResponse & { detail?: string } =
        await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "PDF upload failed");
      }

      setUploaded(true);

      setMessages([
        {
          role: "assistant",
          content: `Successfully uploaded ${data.filename}. You can now ask questions!`,
        },
      ]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong"
      );
    } finally {
      setUploading(false);
    }
  };

  // Ask question
  const handleAsk = async (): Promise<void> => {
    if (!question.trim() || !uploaded || loading) {
      return;
    }

    const userQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: userQuestion,
      },
    ]);

    setQuestion("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userQuestion,
        }),
      });

      const data: QuestionResponse & { detail?: string } =
        await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Question failed");
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong"
      );
    } finally {
      setLoading(false);
    }
  };

  // Handle PDF selection
  const handleFileChange = (
    event: React.ChangeEvent<HTMLInputElement>
  ): void => {
    const selectedFile = event.target.files?.[0] ?? null;

    setFile(selectedFile);
    setUploaded(false);
    setMessages([]);
    setError("");
  };

  // Handle Enter key
  const handleKeyDown = (
    event: React.KeyboardEvent<HTMLInputElement>
  ): void => {
    if (event.key === "Enter") {
      handleAsk();
    }
  };

  return (
    <div className="app">

      {/* Header */}
      <header className="header">
        <h2>AI PDF Assistant</h2>
        <span>RAG Project</span>
      </header>

      <main className="container">

        {/* PDF Upload Section */}
        <section className="upload-section">
          <h3>Upload your PDF</h3>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
          />

          <button
            onClick={handleUpload}
            disabled={uploading || !file}
          >
            {uploading ? "Uploading..." : "Upload PDF"}
          </button>

          {file && <p>Selected: {file.name}</p>}

          {uploaded && (
            <p className="success">
              PDF uploaded successfully!
            </p>
          )}
        </section>

        {/* Chat Section */}
        <section className="chat-section">
          <h3>Ask your PDF</h3>

          <div className="chat-box">

            {messages.length === 0 && (
              <p className="empty">
                Upload a PDF to start chatting.
              </p>
            )}

            {messages.map((message, index) => (
              <div
                key={index}
                className={`message ${message.role}`}
              >
                <strong>
                  {message.role === "user" ? "You" : "AI"}
                </strong>

                <p>{message.content}</p>
              </div>
            ))}

            {loading && (
              <p className="loading">
                AI is thinking...
              </p>
            )}

          </div>

          {/* Question Input */}
          <div className="input-area">

            <input
              type="text"
              placeholder="Ask a question about your PDF..."
              value={question}
              disabled={!uploaded || loading}
              onChange={(event) =>
                setQuestion(event.target.value)
              }
              onKeyDown={handleKeyDown}
            />

            <button
              onClick={handleAsk}
              disabled={
                !uploaded || loading || !question.trim()
              }
            >
              Send
            </button>

          </div>
        </section>

        {/* Error Message */}
        {error && (
          <p className="error">
            {error}
          </p>
        )}

      </main>
    </div>
  );
}

export default App;
