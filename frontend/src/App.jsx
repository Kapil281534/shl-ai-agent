import { useState } from "react"
import axios from "axios"

function App() {

  const [query, setQuery] = useState("")
  const [loading, setLoading] = useState(false)
  const [messages, setMessages] = useState([])
  const [results, setResults] = useState([])
  const [error, setError] = useState("")

  async function handleSearch() {

    if (!query.trim()) return

    setLoading(true)
    setError("")

    // new user message
    const updatedMessages = [
      ...messages,
      {
        role: "user",
        content: query
      }
    ]

    // show user message in UI
    setMessages(updatedMessages)

    try {

      const response = await axios.post(
        "http://127.0.0.1:8000/chat",
        {
          messages: updatedMessages
        }
      )

      // assistant reply
      const assistantMessage = {
        role: "assistant",
        content: response.data.reply
      }

      setMessages([
        ...updatedMessages,
        assistantMessage
      ])

      setResults(response.data.recommendations || [])

      setQuery("")

    } catch (err) {

      console.log(err)

      setError("Failed to connect with backend server.")

    } finally {

      setLoading(false)
    }
  }

  return (

    <div className="min-h-screen bg-gradient-to-br from-black via-gray-900 to-black text-white p-6 md:p-10">

      {/* HEADER */}

      <div className="text-center mb-10">

        <h1 className="text-5xl md:text-6xl font-extrabold text-green-400 drop-shadow-lg">
          SHL AI Assessment Agent 🚀
        </h1>

        <p className="text-gray-400 mt-4 text-lg">
          Conversational SHL Assessment Recommendation System
        </p>

      </div>

      {/* INPUT SECTION */}

      <div className="flex flex-col md:flex-row gap-4 max-w-5xl mx-auto">

        <input
          type="text"
          placeholder="Example: Hiring a Java backend developer with communication skills"
          className="flex-1 p-5 rounded-2xl bg-white text-black text-lg outline-none shadow-2xl"
          value={query}

          onChange={(e) => setQuery(e.target.value)}

          onKeyDown={(e) => {

            if (e.key === "Enter") {
              handleSearch()
            }
          }}
        />

        <button
          onClick={handleSearch}
          disabled={loading}
          className="bg-green-500 hover:bg-green-400 transition-all duration-300 px-8 py-5 rounded-2xl text-black font-bold text-xl shadow-2xl"
        >
          {loading ? "Thinking..." : "Send"}
        </button>

      </div>

      {/* ERROR */}

      {
        error && (

          <div className="text-red-400 text-center mt-6 font-bold">
            {error}
          </div>
        )
      }

      {/* CHAT */}

      <div className="max-w-5xl mx-auto mt-10 space-y-5">

        {
          messages.map((msg, index) => (

            <div
              key={index}
              className={`p-5 rounded-2xl shadow-xl max-w-4xl ${
                msg.role === "user"
                  ? "bg-green-500 text-black ml-auto"
                  : "bg-white/10 border border-green-400"
              }`}
            >

              <div className="font-bold mb-2">
                {msg.role === "user" ? "You" : "SHL Agent"}
              </div>

              <div className="leading-7">
                {msg.content}
              </div>

            </div>
          ))
        }

      </div>

      {/* LOADING */}

      {
        loading && (

          <div className="text-center mt-8 text-green-400 text-xl animate-pulse">
            Searching SHL assessments...
          </div>
        )
      }

      {/* RESULTS */}

      {
        results.length > 0 && (

          <div className="max-w-7xl mx-auto mt-14">

            <h2 className="text-4xl font-bold text-green-400 mb-10 text-center">
              Recommended Assessments
            </h2>

            <div className="grid md:grid-cols-2 gap-8">

              {
                results.map((item, index) => (

                  <div
                    key={index}
                    className="bg-white/10 backdrop-blur-lg border border-green-400 rounded-3xl p-7 shadow-2xl hover:scale-105 transition-all duration-300"
                  >

                    {/* NAME */}

                    <h2 className="text-2xl font-bold text-green-400 mb-5">
                      {item.name}
                    </h2>

                    {/* DESCRIPTION */}

                    <p className="text-gray-200 leading-7 mb-6">

                      {
                        item.description
                          ? item.description.slice(0, 250)
                          : "No description available."
                      }

                    </p>

                    {/* DETAILS */}

                    <div className="space-y-3 text-md">

                      <p>
                        <span className="font-bold text-green-300">
                          Test Type:
                        </span>
                        {" "}
                        {item.test_type || "N/A"}
                      </p>

                      <p>
                        <span className="font-bold text-green-300">
                          Remote Testing:
                        </span>
                        {" "}
                        {item.remote_testing || "N/A"}
                      </p>

                      <p>
                        <span className="font-bold text-green-300">
                          Duration:
                        </span>
                        {" "}
                        {item.duration || "N/A"}
                      </p>

                      <p>
                        <span className="font-bold text-green-300">
                          Match Score:
                        </span>
                        {" "}
                        {item.final_score || "N/A"}
                      </p>

                    </div>

                    {/* BUTTON */}

                    <a
                      href={item.link}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-block mt-7 bg-green-500 hover:bg-green-400 transition-all duration-300 px-6 py-4 rounded-2xl text-black font-bold text-lg shadow-xl"
                    >
                      Open Assessment
                    </a>

                  </div>
                ))
              }

            </div>

          </div>
        )
      }

    </div>
  )
}

export default App