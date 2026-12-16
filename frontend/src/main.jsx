import React from "react"
import {createRoot} from "react-dom/client"
import App from "./App"
import "@fontsource/dm-sans/latin-400.css"
import "@fontsource/dm-sans/latin-700.css"
import "@fontsource/fraunces/latin-600.css"
import "./styles/style.css"

createRoot(document.getElementById("root")).render(<App />)