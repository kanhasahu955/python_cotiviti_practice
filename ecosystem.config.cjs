/**
 * PM2 process file for bare-metal / VM production (no Docker).
 * Install: npm i -g pm2
 * Start:   pm2 start ecosystem.config.cjs
 * Logs:    pm2 logs
 *
 * Requires .venv and dependencies installed (make install-uv).
 * Adjust `cwd` if you deploy outside the repo root.
 */
const path = require("path");
const root = path.resolve(__dirname);

const py = path.join(root, ".venv", "bin", "python");
const python = require("fs").existsSync(py) ? py : "python3";

module.exports = {
  apps: [
    {
      name: "autoforge-streamlit",
      cwd: root,
      script: python,
      args: "-m streamlit run app/main.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true",
      env: {
        APP_ENV: "production",
        LOG_LEVEL: "INFO",
        LOG_FORMAT: "text",
        PYTHONUNBUFFERED: "1",
      },
      error_file: path.join(root, "logs/pm2/streamlit-error.log"),
      out_file: path.join(root, "logs/pm2/streamlit-out.log"),
      merge_logs: true,
      autorestart: true,
      max_restarts: 20,
      min_uptime: "10s",
    },
    {
      name: "autoforge-capture-api",
      cwd: path.join(root, "app"),
      script: python,
      args: "-m uvicorn interview_capture_api:app --host 0.0.0.0 --port 8777",
      env: {
        APP_ENV: "production",
        LOG_LEVEL: "INFO",
        LOG_FORMAT: "text",
        PYTHONUNBUFFERED: "1",
      },
      error_file: path.join(root, "logs/pm2/capture-error.log"),
      out_file: path.join(root, "logs/pm2/capture-out.log"),
      merge_logs: true,
      autorestart: true,
    },
    {
      name: "cotiviti-proctor-api",
      cwd: path.join(root, "app"),
      script: python,
      args: "-m uvicorn proctor_opencv_api:app --host 0.0.0.0 --port 8778",
      env: {
        APP_ENV: "production",
        LOG_LEVEL: "INFO",
        LOG_FORMAT: "text",
        PYTHONUNBUFFERED: "1",
      },
      error_file: path.join(root, "logs/pm2/proctor-error.log"),
      out_file: path.join(root, "logs/pm2/proctor-out.log"),
      merge_logs: true,
      autorestart: true,
    },
    {
      name: "autoforge-voice-static",
      cwd: root,
      script: python,
      args: `-m http.server 8765 --directory ${path.join(root, "voice_client")}`,
      env: { PYTHONUNBUFFERED: "1" },
      error_file: path.join(root, "logs/pm2/voice-error.log"),
      out_file: path.join(root, "logs/pm2/voice-out.log"),
      merge_logs: true,
      autorestart: true,
    },
  ],
};
