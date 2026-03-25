import re

with open('C:/Users/Rajat Kumar/Downloads/Swimlane-Digital-AI/frontend/interview-agent.jsx', 'r', encoding='utf-8') as f:
    jsx = f.read()

jsx = re.sub(r'^import \{[^}]+\} from .react.;\n', '', jsx, flags=re.MULTILINE)
jsx = jsx.replace('export default function App()', 'function App()')

# ── Replace doStart with real API version ──
old_doStart = '''  const doStart = useCallback(() => {
    setMsgs([]);
    setDemoIdx(0);
    setTimerStart(Date.now());
    setTimerRun(true);
    setPhase("greeting");

    // Agent speaks greeting
    const entry = DEMO_FLOW[0];
    const delay = Math.max(2200, entry.text.split(" ").length * 95);
    timeoutRef.current = setTimeout(() => {
      if (phaseRef.current !== "greeting") return; // was paused/ended
      addMsg(entry);
      setDemoIdx(1);
      setPhase("awaitingClick");
    }, delay);
  }, [addMsg]);'''

new_doStart = '''  const sessionIdRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const playAudio = useCallback((b64) => {
    return new Promise((resolve) => {
      try {
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const blob = new Blob([bytes], { type: "audio/wav" });
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.onended = () => { URL.revokeObjectURL(url); resolve(); };
        audio.onerror = () => resolve();
        audio.play().catch(() => resolve());
      } catch(e) { resolve(); }
    });
  }, []);

  const doStart = useCallback(async () => {
    setMsgs([]);
    setDemoIdx(0);
    setTimerStart(Date.now());
    setTimerRun(true);
    setPhase("greeting");
    try {
      const sessResp = await fetch("http://localhost:8000/api/sessions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          candidate_name: "Candidate",
          position: "Software Engineer",
          questions: questions.map(q => ({
            question: q.question,
            expected_points: q.expectedPoints || "",
            category: q.category,
          })),
          voice: apiCfg.voice || "priya",
          language: apiCfg.language || "en-IN",
          model: apiCfg.model || "llama-3.3-70b-versatile",
        }),
      });
      const sessData = await sessResp.json();
      sessionIdRef.current = sessData.session.session_id;
      const startResp = await fetch("http://localhost:8000/api/interview/" + sessionIdRef.current + "/start", { method: "POST" });
      const startData = await startResp.json();
      addMsg({ role: "agent", text: startData.agent_text, thinking: startData.thinking });
      if (startData.audio_b64) await playAudio(startData.audio_b64);
      setPhase("awaitingClick");
    } catch (e) {
      console.error("Backend unavailable, using demo:", e);
      const entry = DEMO_FLOW[0];
      const delay = Math.max(2200, entry.text.split(" ").length * 95);
      timeoutRef.current = setTimeout(() => {
        addMsg(entry);
        setDemoIdx(1);
        setPhase("awaitingClick");
      }, delay);
    }
  }, [addMsg, questions, apiCfg, playAudio]);'''

assert old_doStart in jsx, "doStart not found in JSX!"
jsx = jsx.replace(old_doStart, new_doStart)

# ── Replace handleOrbClick with real mic version ──
old_orbClick = '''  const handleOrbClick = useCallback(() => {
    const p = phaseRef.current;

    if (p === "idle") {
      doStart();
      return;
    }

    if (p === "awaitingClick") {
      setPhase("recording");
      return;
    }

    if (p === "recording") {
      // Stop recording → simulate processing
      const cEntry = DEMO_FLOW[demoIdx];
      if (!cEntry || cEntry.role !== "candidate") {
        setPhase("ended"); setTimerRun(false); return;
      }
      setPhase("processing");

      // Simulate STT delay (1.2s)
      timeoutRef.current = setTimeout(() => {
        if (phaseRef.current !== "processing") return;
        addMsg(cEntry);
        const nextI = demoIdx + 1;
        setDemoIdx(nextI);

        const aEntry = DEMO_FLOW[nextI];
        if (aEntry && aEntry.role === "agent") {
          setPhase("speaking");
          const ttsDelay = Math.max(2000, aEntry.text.split(" ").length * 90);
          timeoutRef.current = setTimeout(() => {
            if (!["speaking"].includes(phaseRef.current)) return;
            addMsg(aEntry);
            const nextNext = nextI + 1;
            setDemoIdx(nextNext);
            if (nextNext < DEMO_FLOW.length) {
              setPhase("awaitingClick");
            } else {
              setPhase("ended"); setTimerRun(false);
            }
          }, ttsDelay);
        } else {
          setPhase("ended"); setTimerRun(false);
        }
      }, 1200);
      return;
    }

    if (p === "paused") {
      setTimerRun(true);
      setPhase("awaitingClick");
    }
  }, [demoIdx, doStart, addMsg]);'''

new_orbClick = '''  const handleOrbClick = useCallback(() => {
    const p = phaseRef.current;

    if (p === "idle") { doStart(); return; }

    if (p === "awaitingClick") {
      navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
        audioChunksRef.current = [];
        const mr = new MediaRecorder(stream);
        mr.ondataavailable = e => { if (e.data.size > 0) audioChunksRef.current.push(e.data); };
        mr.start();
        mediaRecorderRef.current = mr;
        setPhase("recording");
      }).catch(err => {
        console.error("Mic access error:", err);
        alert("Microphone access denied. Please allow microphone access and try again.");
      });
      return;
    }

    if (p === "recording") {
      const mr = mediaRecorderRef.current;
      if (!mr) return;
      setPhase("processing");
      mr.onstop = async () => {
        mr.stream.getTracks().forEach(t => t.stop());
        try {
          const blob = new Blob(audioChunksRef.current, { type: "audio/webm" });
          const formData = new FormData();
          formData.append("file", blob, "audio.webm");
          const resp = await fetch("http://localhost:8000/api/interview/" + sessionIdRef.current + "/turn", {
            method: "POST",
            body: formData,
          });
          const data = await resp.json();
          if (data.error) { setPhase("awaitingClick"); return; }
          addMsg({ role: "candidate", text: data.candidate_text });
          setPhase("speaking");
          addMsg({ role: "agent", text: data.agent_text, thinking: data.thinking });
          if (data.audio_b64) await playAudio(data.audio_b64);
          if (phaseRef.current === "speaking") {
            if (data.question_index >= data.total_questions) { setPhase("ended"); setTimerRun(false); }
            else setPhase("awaitingClick");
          }
        } catch (e) {
          console.error("Turn failed:", e);
          setPhase("awaitingClick");
        }
      };
      mr.stop();
      return;
    }

    if (p === "paused") { setTimerRun(true); setPhase("awaitingClick"); }
  }, [doStart, addMsg, playAudio]);'''

assert old_orbClick in jsx, "handleOrbClick not found in JSX!"
jsx = jsx.replace(old_orbClick, new_orbClick)

storage_mock = """window.storage={
  get:k=>Promise.resolve(localStorage.getItem(k)!==null?{value:localStorage.getItem(k)}:null),
  set:(k,v)=>{localStorage.setItem(k,v);return Promise.resolve(true);},
  delete:k=>{localStorage.removeItem(k);return Promise.resolve(true);},
  list:prefix=>{const keys=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.startsWith(prefix))keys.push(k);}return Promise.resolve({keys});}
};"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <title>VoxHire.ai — Voice Interview Agent</title>
  <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
  <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
  <style>body{{margin:0;padding:0;background:#07070d}}</style>
</head>
<body>
<div id="root"></div>
<script>
{storage_mock}
</script>
<script type="text/babel">
const {{useState,useEffect,useRef,useCallback}}=React;

{jsx}

ReactDOM.createRoot(document.getElementById("root")).render(<App/>);
</script>
</body>
</html>
"""

with open('C:/Users/Rajat Kumar/Downloads/Swimlane-Digital-AI/frontend/interview-agent.html', 'w', encoding='utf-8') as f:
    f.write(html)

assert 'playAudio' in html
assert 'MediaRecorder' in html
assert 'localhost:8000' in html
print("SUCCESS - voice-enabled HTML written:", len(html), "bytes")
