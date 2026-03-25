with open('C:/Users/Rajat Kumar/Downloads/interview-agent.html', 'r', encoding='utf-8') as f:
    html = f.read()

old = '''          const resp = await fetch("http://localhost:8000/api/interview/" + sessionIdRef.current + "/turn", {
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
          }'''

new = '''          const resp = await fetch("http://localhost:8000/api/interview/" + sessionIdRef.current + "/fast-turn", {
            method: "POST",
            body: formData,
          });
          const data = await resp.json();
          if (data.error) { setPhase("awaitingClick"); return; }
          addMsg({ role: "candidate", text: data.candidate_text });
          setPhase("speaking");
          addMsg({ role: "agent", text: data.agent_text, thinking: data.thinking });
          // Play sentence chunks as they arrive — first chunk plays ~2s earlier than waiting for full audio
          const chunks = data.audio_chunks && data.audio_chunks.length > 0
            ? data.audio_chunks
            : (data.audio_b64 ? [data.audio_b64] : []);
          for (const chunk of chunks) {
            if (phaseRef.current !== "speaking") break;
            await playAudio(chunk);
          }
          if (phaseRef.current === "speaking") {
            if (data.question_index >= data.total_questions) { setPhase("ended"); setTimerRun(false); }
            else setPhase("awaitingClick");
          }'''

assert old in html, "Pattern not found in HTML!"
html = html.replace(old, new)

with open('C:/Users/Rajat Kumar/Downloads/interview-agent.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Done - fast-turn with chunked audio applied to HTML")
