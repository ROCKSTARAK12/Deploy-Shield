import html

def esc(s: str) -> str:
    return html.escape(str(s), quote=False)

def code_block(code: str) -> str:
    return f"<pre><code>{esc(code.strip())}</code></pre>"

def hinglish_box(title: str, body_html: str) -> str:
    return f'<div class="box hinglish"><span class="box-title">{esc(title)} (Hinglish)</span>{body_html}</div>'

def viva_box(title: str, speak_text: str) -> str:
    return f'<div class="box viva-eng"><span class="box-title">{esc(title)} (Speak in Viva)</span><p>{speak_text}</p></div>'

def warn_box(title: str, body_html: str) -> str:
    return f'<div class="box warn"><span class="box-title">{esc(title)}</span>{body_html}</div>'

def tip_box(title: str, body_html: str) -> str:
    return f'<div class="box tip"><span class="box-title">{esc(title)}</span>{body_html}</div>'

def concept_card(
    name: str,
    what: str,
    analogy: str,
    why: str,
    how: str,
    where_used: str,
    impl_file: str,
    configured: str,
    why_cfg: str,
    if_removed: str,
    prof_q: str,
    eng_ans: str,
    follow_q: str,
    follow_ans: str,
) -> str:
    return f"""
<div class="concept-card">
  <div class="concept-head">{esc(name)} — 12-Point Viva Mastery</div>
  <table>
    <tbody>
      <tr><th style="width:24%">1. What is it?</th><td>{what}</td></tr>
      <tr><th>2. Real-Life Analogy</th><td>{analogy}</td></tr>
      <tr><th>3. Why do we need it?</th><td>{why}</td></tr>
      <tr><th>4. How it works internally</th><td>{how}</td></tr>
      <tr><th>5. Where used in project</th><td>{where_used}</td></tr>
      <tr><th>6. File implementing it</th><td><code>{esc(impl_file)}</code></td></tr>
      <tr><th>7. What we configured</th><td>{configured}</td></tr>
      <tr><th>8. Why this configuration</th><td>{why_cfg}</td></tr>
      <tr><th>9. If removed?</th><td>{if_removed}</td></tr>
      <tr><th>10. Professor Question</th><td><strong>{esc(prof_q)}</strong></td></tr>
      <tr><th>11. Speak in Viva (English)</th><td><em>"{eng_ans}"</em></td></tr>
      <tr><th>12. Follow-up &amp; Answer</th><td><strong>Q:</strong> {esc(follow_q)}<br><strong>A:</strong> {follow_ans}</td></tr>
    </tbody>
  </table>
</div>
"""

def qa_card(num: int, q: str, hinglish: str, eng: str, follow_q: str, follow_a: str, ref: str, must: bool = False, risk: bool = False) -> str:
    badges = ""
    if must:
        badges += '<span class="badge-must">MUST KNOW</span>'
    if risk:
        badges += '<span class="badge-risk">HIGH RISK</span>'
    return f"""
<div class="qa-item">
  <div class="qa-q">{badges}Q{num}. {esc(q)}</div>
  <p><strong>Hinglish:</strong> {hinglish}</p>
  <p><strong>Speak in Viva (English):</strong> <em>"{eng}"</em></p>
  <p><strong>Follow-up:</strong> {esc(follow_q)} &rarr; {follow_a}</p>
  <p style="font-size:8.2pt;color:#475569;margin-bottom:0;"><strong>Project Reference:</strong> <code>{esc(ref)}</code></p>
</div>
"""
