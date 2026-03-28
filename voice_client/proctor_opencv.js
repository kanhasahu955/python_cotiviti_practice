/**
 * Browser OpenCV.js proctoring: mean luminance (dim light), Haar face count, frame motion.
 * Loaded as a classic script; exposes window.__proctorOpenCv.
 */
(function () {
  const CV_URLS = [
    "https://cdn.jsdelivr.net/npm/@techstark/opencv-js@4.10.0-build.1/dist/opencv.js",
    "https://unpkg.com/@techstark/opencv-js@4.10.0-build.1/dist/opencv.js",
    "https://cdn.jsdelivr.net/npm/@techstark/opencv-js@4.9.0-build.1/dist/opencv.js",
    "https://unpkg.com/@techstark/opencv-js@4.9.0-build.1/dist/opencv.js",
  ];
  const HAAR_URLS = [
    "https://cdn.jsdelivr.net/gh/opencv/opencv@4.10.0/data/haarcascades/haarcascade_frontalface_default.xml",
    "https://cdn.jsdelivr.net/gh/opencv/opencv@4.5.5/data/haarcascades/haarcascade_frontalface_default.xml",
  ];

  let loadPromise = null;
  let cascade = null;
  let prevGray = null;
  let scriptInjected = false;

  function removeFailedScript() {
    const s = document.querySelector('script[data-opencv-loader="1"]');
    if (s) s.remove();
    scriptInjected = false;
    try {
      delete window.cv;
    } catch (_) {}
  }

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.crossOrigin = "anonymous";
      s.dataset.opencvLoader = "1";
      s.onload = () => {
        scriptInjected = true;
        resolve();
      };
      s.onerror = () => reject(new Error("Failed to load OpenCV.js from " + src));
      document.head.appendChild(s);
    });
  }

  async function loadCvScript() {
    if (document.querySelector('script[data-opencv-loader="1"]') && typeof cv !== "undefined") {
      return;
    }
    if (document.querySelector('script[data-opencv-loader="1"]')) {
      removeFailedScript();
    }
    let lastErr = null;
    for (const url of CV_URLS) {
      try {
        await loadScript(url);
        return;
      } catch (e) {
        lastErr = e;
        removeFailedScript();
      }
    }
    throw lastErr || new Error("All OpenCV CDN URLs failed");
  }

  function cvRuntimeReady() {
    try {
      return typeof cv !== "undefined" && cv.Mat && typeof cv.imread === "function";
    } catch (_) {
      return false;
    }
  }

  async function ensureCv() {
    if (cvRuntimeReady()) return true;

    try {
      await loadCvScript();
    } catch (e) {
      console.warn("OpenCV script load:", e);
      return false;
    }

    await new Promise((resolve) => {
      let settled = false;
      const done = () => {
        if (settled) return;
        settled = true;
        resolve();
      };

      const tryFinish = () => {
        if (cvRuntimeReady()) done();
      };

      if (typeof cv !== "undefined") {
        const prev = cv.onRuntimeInitialized;
        cv.onRuntimeInitialized = function () {
          try {
            if (typeof prev === "function") prev.apply(this, arguments);
          } catch (_) {}
          requestAnimationFrame(tryFinish);
        };
      }

      const t0 = Date.now();
      const maxMs = 90000;
      const tick = () => {
        tryFinish();
        if (settled) return;
        if (Date.now() - t0 > maxMs) {
          done();
          return;
        }
        requestAnimationFrame(tick);
      };
      tick();
    });

    return cvRuntimeReady();
  }

  async function ensureCascade() {
    if (cascade) return true;
    const ok = await ensureCv();
    if (!ok) return false;
    let buf = null;
    for (const u of HAAR_URLS) {
      try {
        const resp = await fetch(u);
        if (!resp.ok) continue;
        buf = await resp.arrayBuffer();
        break;
      } catch (_) {
        /* try next */
      }
    }
    if (!buf) {
      console.warn("OpenCV Haar: all cascade URLs failed");
      return false;
    }
    try {
      const data = new Uint8Array(buf);
      try {
        cv.FS_createDataFile("/", "haarcascade_frontalface_default.xml", data, true, false, false);
      } catch (_) {
        /* already created */
      }
      cascade = new cv.CascadeClassifier();
      cascade.load("haarcascade_frontalface_default.xml");
      return true;
    } catch (e) {
      console.warn("OpenCV Haar load failed:", e);
      return false;
    }
  }

  window.__proctorOpenCv = {
    state: "idle",
    load() {
      if (!loadPromise) {
        loadPromise = (async () => {
          window.__proctorOpenCv.state = "loading";
          try {
            const cvOk = await ensureCv();
            if (!cvOk) {
              window.__proctorOpenCv.state = "failed";
              loadPromise = null;
              return false;
            }
            const haarOk = await ensureCascade();
            window.__proctorOpenCv.state = haarOk ? "ready" : "partial";
            return true;
          } catch (e) {
            console.warn("OpenCV proctor init:", e);
            window.__proctorOpenCv.state = "failed";
            loadPromise = null;
            return false;
          }
        })();
      }
      return loadPromise;
    },

    /**
     * @param {HTMLVideoElement} vid
     * @param {HTMLCanvasElement} canvas  small buffer e.g. 320x180
     * @returns {{ brightness: number, faceCount: number, motion: number } | null}
     */
    analyzeFrame(vid, canvas) {
      if (!vid || vid.readyState < 2 || !canvas) return null;
      if (typeof cv === "undefined" || !cv.Mat) return null;

      const ctx = canvas.getContext("2d");
      if (!ctx) return null;
      const w = canvas.width;
      const h = canvas.height;
      ctx.save();
      ctx.translate(w, 0);
      ctx.scale(-1, 1);
      ctx.drawImage(vid, 0, 0, w, h);
      ctx.restore();

      let src;
      let gray;
      let faces = null;
      try {
        // Some builds expect a canvas id string; element reference works in others.
        const cid = canvas.id || "proctor-cv-canvas";
        try {
          src = cv.imread(cid);
        } catch (_) {
          src = cv.imread(canvas);
        }
        if (!src || src.rows < 2 || src.cols < 2) {
          try {
            src?.delete();
          } catch (_) {}
          return null;
        }
        gray = new cv.Mat();
        cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
        const meanScalar = cv.mean(gray);
        const brightness = meanScalar.data64F[0];

        let faceCount = 0;
        if (cascade) {
          faces = new cv.RectVector();
          const minSz = new cv.Size(28, 28);
          const maxSz = new cv.Size(0, 0);
          cascade.detectMultiScale(gray, faces, 1.12, 3, 0, minSz, maxSz);
          faceCount = faces.size();
        }

        let motion = 0;
        if (prevGray && prevGray.rows === gray.rows && prevGray.cols === gray.cols) {
          const diff = new cv.Mat();
          cv.absdiff(gray, prevGray, diff);
          motion = cv.mean(diff).data64F[0];
          diff.delete();
        }
        try {
          prevGray?.delete();
        } catch (_) {}
        prevGray = gray.clone();

        return { brightness, faceCount, motion };
      } catch (e) {
        console.warn("OpenCV analyzeFrame:", e);
        return null;
      } finally {
        try {
          src?.delete();
        } catch (_) {}
        try {
          gray?.delete();
        } catch (_) {}
        try {
          faces?.delete();
        } catch (_) {}
      }
    },

    resetMotion() {
      try {
        prevGray?.delete();
      } catch (_) {}
      prevGray = null;
    },
  };
})();
