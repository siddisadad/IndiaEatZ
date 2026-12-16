const apiTarget = process.env.VITE_API_PROXY_TARGET || "http://127.0.0.1:5000"

export default {
	server: {
		proxy: {
			"/api": apiTarget,
		},
	},
}
