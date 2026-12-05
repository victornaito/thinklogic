import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

const FPS = 30;
const F = (s: number) => Math.round(s * FPS);
const BG = '#1B1033', GRID = '#2A1A4D', CARD = '#3B2670', YEL = '#FFD23F', GRN = '#2ECC71', RED = '#E74C3C';
const font = `'GeistQuiz', 'Inter', sans-serif`;

type QData = {n: number; start: number; q: string; opts: string[]; right: number; expl: string};
const QS: QData[] = [
  {n: 1, start: 8, q: 'Inflação em 5% e seu dinheiro parado na conta…', opts: ['Vale o mesmo', 'Perde poder de compra', 'Rende sozinho'], right: 1, expl: 'Inflação corrói o dinheiro parado.'},
  {n: 2, start: 14.5, q: 'Reserva de emergência é…', opts: ['Dinheiro para viajar', 'Dinheiro para imprevistos, fácil de sacar', 'Dinheiro em ações'], right: 1, expl: 'Para imprevistos. Sem risco.'},
  {n: 3, start: 21, q: 'Juros compostos funcionam melhor quando…', opts: ['Você aplica uma vez só', 'Aplica e deixa o tempo trabalhar', 'Tira o dinheiro toda hora'], right: 1, expl: 'Tempo + constância = bola de neve ❄️'},
  {n: 4, start: 29.5, q: 'Pagar só o mínimo do cartão…', opts: ['É boa estratégia', 'Gera uma das dívidas mais caras', 'Não faz diferença'], right: 1, expl: 'Os juros do rotativo estão entre os mais altos.'},
  {n: 5, start: 36, q: 'O 13º deve ir primeiro para…', opts: ['Gastar tudo no Natal', 'Quitar dívida cara ou formar reserva', 'Comprar o que sobrar'], right: 1, expl: 'Para não começar o ano no vermelho.'},
];

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const pop = (frame: number, delay = 0, dur = 14) => interpolate(frame - delay, [0, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});

const Background: React.FC<{dark?: boolean}> = ({dark}) => {
  const f = useCurrentFrame();
  const o = (f * 0.6) % 80;
  return (
    <AbsoluteFill style={{background: dark ? '#000' : BG}}>
      {!dark && (
        <AbsoluteFill style={{
          backgroundImage: `linear-gradient(${GRID} 2px, transparent 2px), linear-gradient(90deg, ${GRID} 2px, transparent 2px)`,
          backgroundSize: '80px 80px', backgroundPosition: `${o}px ${o}px`, opacity: 0.7,
        }} />
      )}
      {!dark && <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%, transparent 30%, rgba(0,0,0,0.55) 100%)'}} />}
    </AbsoluteFill>
  );
};

const Dots: React.FC<{filled: number; mode?: 'progress' | 'result'}> = ({filled, mode = 'progress'}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', top: 270, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 28}}>
      {[0, 1, 2, 3, 4].map((i) => {
        const on = i < filled;
        const sc = on ? 1 : 0.85;
        return (
          <div key={i} style={{
            width: 62, height: 62, borderRadius: 31, boxSizing: 'border-box',
            background: on ? (mode === 'result' ? GRN : YEL) : 'transparent',
            border: `5px solid ${on ? (mode === 'result' ? GRN : YEL) : '#6B55A8'}`,
            transform: `scale(${sc})`, color: BG, fontWeight: 900, fontSize: 36,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>{mode === 'result' && on ? '✓' : ''}</div>
        );
      })}
    </div>
  );
};

const Words: React.FC<{text: string; start?: number; size: number; color?: string; gap?: number; highlight?: string[]}> = ({text, start = 0, size, color = '#fff', gap = 3, highlight = []}) => {
  const f = useCurrentFrame();
  return (
    <div style={{fontSize: size, fontWeight: 900, lineHeight: 1.1, textAlign: 'center', color, letterSpacing: -1}}>
      {text.split(' ').map((w, i) => {
        const p = pop(f, start + i * gap, 10);
        const hl = highlight.includes(w.replace(/[.,…!?]/g, '').toUpperCase());
        return (
          <span key={i} style={{display: 'inline-block', marginRight: size * 0.25, opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${0.8 + 0.2 * p})`, color: hl ? YEL : color}}>{w}</span>
        );
      })}
    </div>
  );
};

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const lines = [{t: 'VOCÊ NÃO SABE', c: '#fff', s: 0}, {t: 'TANTO DE DINHEIRO', c: YEL, s: F(1)}, {t: 'QUANTO ACHA.', c: '#fff', s: F(2)}];
  const shake = f > F(2) && f < F(2) + 8 ? Math.sin(f * 4) * 8 : 0;
  return (
    <AbsoluteFill>
      <Background dark />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 30, paddingBottom: 100}}>
        {lines.map((l, i) => {
          const p = pop(f, l.s, 8);
          const z = 1 + (f >= l.s ? Math.max(0, 1 - (f - l.s) / 40) * 0.12 : 0);
          return (
            <div key={i} style={{fontSize: 104, whiteSpace: 'nowrap', fontWeight: 900, color: l.c, textAlign: 'center', opacity: p, transform: `translate(${shake}px,0) scale(${(0.7 + 0.3 * p) * z})`, letterSpacing: -3, lineHeight: 1}}>{l.t}</div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Stat: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [F(0.4), F(1.3)], [0, 55], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  const landed = f >= F(1.3);
  const sc = landed ? 1 + Math.max(0, 1 - (f - F(1.3)) / 12) * 0.18 : 1;
  return (
    <AbsoluteFill>
      <Background />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 140}}>
        <div style={{fontSize: 360, fontWeight: 900, color: YEL, lineHeight: 1, transform: `scale(${sc})`, letterSpacing: -10, opacity: pop(f, 0, 6)}}>{v}%</div>
        <div style={{opacity: pop(f, F(1.4)), transform: `translateY(${(1 - pop(f, F(1.4))) * 30}px)`, marginTop: 30, width: 900}}>
          <div style={{fontSize: 66, fontWeight: 800, color: '#fff', textAlign: 'center', lineHeight: 1.15}}>dos brasileiros entendem pouco ou nada de finanças</div>
        </div>
        <div style={{opacity: pop(f, F(3.4)), marginTop: 60, fontSize: 56, fontWeight: 900, color: BG, background: YEL, padding: '18px 44px', borderRadius: 60}}>Teste de 60 segundos 👇</div>
      </AbsoluteFill>
      <div style={{position: 'absolute', bottom: 430, width: '100%', textAlign: 'center', fontSize: 28, color: '#B9A9E6', opacity: pop(f, F(1.6))}}>Fonte: [pesquisa, ano]</div>
    </AbsoluteFill>
  );
};

const Question: React.FC<{d: QData}> = ({d}) => {
  const f = useCurrentFrame();
  const letters = ['A', 'B', 'C'];
  const revealAt = F(5);
  const revealed = f >= revealAt;
  const timerP = interpolate(f, [F(3), F(5)], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const timerColor = timerP > 0.5 ? YEL : RED;
  const outP = interpolate(f, [F(6.2), F(6.5)], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const flash = revealed ? Math.max(0, 1 - (f - revealAt) / 8) * 0.18 : 0;
  return (
    <AbsoluteFill style={{opacity: outP}}>
      <Background />
      <AbsoluteFill style={{background: GRN, opacity: flash}} />
      <Dots filled={d.n - 1 + (revealed ? 1 : 0)} />
      <div style={{position: 'absolute', top: 390, left: 0, right: 0, textAlign: 'center', opacity: pop(f, 0, 8), transform: `scale(${0.6 + 0.4 * pop(f, 0, 8)})`}}>
        <span style={{fontSize: 40, fontWeight: 900, color: BG, background: YEL, padding: '10px 30px', borderRadius: 40, letterSpacing: 2}}>PERGUNTA {d.n}/5</span>
      </div>
      <div style={{position: 'absolute', top: 500, left: 90, right: 90, minHeight: 220, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <Words text={d.q} start={F(0.3)} size={d.q.length > 38 ? 72 : 84} highlight={[]} />
      </div>
      <div style={{position: 'absolute', top: 760, left: 90, right: 90, display: 'flex', flexDirection: 'column', gap: 28}}>
        {d.opts.map((o, i) => {
          const p = pop(f, F(1.2) + i * F(0.4), 12);
          const isRight = i === d.right;
          let bg = CARD, border = '#5B43A0', op = 1, sc = 1;
          if (revealed) {
            if (isRight) {
              bg = GRN; border = '#fff';
              const k = f - revealAt; sc = 1 + Math.sin(Math.min(k, 18) / 18 * Math.PI) * 0.06;
            } else { bg = '#241747'; border = '#3a2a66'; op = 0.45; }
          }
          return (
            <div key={i} style={{
              height: 180, borderRadius: 40, background: bg, border: `5px solid ${border}`, display: 'flex', alignItems: 'center', padding: '0 40px', gap: 36, boxSizing: 'border-box',
              opacity: p * op, transform: `translateY(${(1 - p) * 200}px) scale(${sc})`, boxShadow: revealed && isRight ? `0 0 60px ${GRN}88` : '0 10px 30px rgba(0,0,0,.35)',
            }}>
              <div style={{width: 92, height: 92, borderRadius: 46, flexShrink: 0, background: revealed && isRight ? '#fff' : YEL, color: BG, fontSize: 56, fontWeight: 900, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                {revealed && isRight ? '✓' : letters[i]}
              </div>
              <div style={{fontSize: o.length > 28 ? 46 : 56, fontWeight: 800, color: '#fff', lineHeight: 1.1, letterSpacing: -0.5}}>{o}</div>
            </div>
          );
        })}
      </div>
      {!revealed && f >= F(3) && (
        <div style={{position: 'absolute', top: 1440, left: 90, right: 90}}>
          <div style={{height: 36, borderRadius: 20, background: '#2A1A4D', overflow: 'hidden', border: '4px solid #4B3690'}}>
            <div style={{height: '100%', width: `${timerP * 100}%`, background: timerColor, borderRadius: 20}} />
          </div>
        </div>
      )}
      {revealed && (
        <div style={{position: 'absolute', top: 1420, left: 60, right: 60, opacity: pop(f, revealAt + 2, 10), transform: `translateY(${(1 - pop(f, revealAt + 2, 10)) * 30}px)`}}>
          <div style={{fontSize: 52, fontWeight: 900, color: YEL, textAlign: 'center', lineHeight: 1.15}}>{d.expl}</div>
        </div>
      )}
    </AbsoluteFill>
  );
};

const ReHook: React.FC = () => {
  const f = useCurrentFrame();
  const sh = f > F(0.9) ? Math.sin(f * 3) * 4 : 0;
  return (
    <AbsoluteFill>
      <Background />
      <Dots filled={3} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 40, paddingBottom: 60}}>
        <div style={{fontSize: 150, fontWeight: 900, color: YEL, opacity: pop(f, 0, 8), transform: `scale(${0.6 + 0.4 * pop(f, 0, 8)})`, letterSpacing: -3}}>FALTAM 2…</div>
        <div style={{width: 900, textAlign: 'center', fontSize: 76, fontWeight: 900, color: '#fff', lineHeight: 1.1, opacity: pop(f, F(0.8), 10), transform: `translate(${sh}px,0)`}}>A PRÓXIMA PEGA MUITA GENTE 👀</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Result: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Background />
      <Dots filled={5} mode="result" />
      <div style={{position: 'absolute', top: 400, left: 70, right: 70, textAlign: 'center', opacity: pop(f, 0, 10), transform: `scale(${0.7 + 0.3 * pop(f, 0, 10)})`}}>
        <div style={{fontSize: 110, fontWeight: 900, color: '#fff', lineHeight: 1.05, letterSpacing: -2}}>QUANTAS VOCÊ <span style={{color: YEL}}>ACERTOU?</span></div>
      </div>
      <div style={{position: 'absolute', top: 780, left: 90, right: 90, display: 'flex', flexDirection: 'column', gap: 24}}>
        {[['0–2', 'Hora de estudar 📚', RED], ['3–4', 'Quase lá 💪', YEL], ['5', 'Mestre do dinheiro 🏆', GRN]].map(([n, t, c], i) => {
          const p = pop(f, F(1.2) + i * F(0.5), 12);
          return (
            <div key={i} style={{height: 150, borderRadius: 36, background: CARD, border: `5px solid ${c}`, display: 'flex', alignItems: 'center', padding: '0 36px', gap: 30, opacity: p, transform: `translateX(${(1 - p) * -400}px)`}}>
              <div style={{fontSize: 70, fontWeight: 900, color: c as string, width: 170}}>{n}</div>
              <div style={{fontSize: 52, fontWeight: 800, color: '#fff'}}>{t}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', top: 1340, left: 40, right: 40, textAlign: 'center', opacity: pop(f, F(3.6), 12)}}>
        <div style={{display: 'inline-block', fontSize: 56, fontWeight: 900, color: BG, background: YEL, padding: '18px 40px', borderRadius: 60}}>COMENTA SEU RESULTADO 👇</div>
        <div style={{marginTop: 24, fontSize: 44, fontWeight: 800, color: '#fff'}}>Salva e manda pra alguém</div>
      </div>
    </AbsoluteFill>
  );
};

export const Quiz: React.FC = () => (
  <AbsoluteFill style={{fontFamily: font, background: BG}}>
    <style>{`@font-face{font-family:'GeistQuiz';src:url('${staticFile('Geist-Variable.ttf')}');font-weight:100 900;}`}</style>
    <Audio src={staticFile('trilha.wav')} />
    <Sequence from={0} durationInFrames={F(3)}><Hook /></Sequence>
    <Sequence from={F(3)} durationInFrames={F(5)}><Stat /></Sequence>
    {QS.map((d) => (
      <Sequence key={d.n} from={F(d.start)} durationInFrames={F(6.5)}><Question d={d} /></Sequence>
    ))}
    <Sequence from={F(27.5)} durationInFrames={F(2)}><ReHook /></Sequence>
    <Sequence from={F(42.5)} durationInFrames={F(7.5)}><Result /></Sequence>
  </AbsoluteFill>
);
