import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
    plugins: [react()],
    server: {
        watch: {
            usePolling: true, // Вмикає постійне опитування файлів (для WSL)
        },
        host: true, // Дозволяє доступ до сервера ззовні (для Docker)
        port: 3000,
    },
})
