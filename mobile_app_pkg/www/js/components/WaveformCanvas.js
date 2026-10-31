/**
 * js/components/WaveformCanvas.js
 * Renders dynamic live audio waveform bars on an HTML5 Canvas.
 */

export class WaveformCanvas {
  constructor(canvasElement) {
    this.canvas = canvasElement;
    this.ctx = canvasElement.getContext('2d');
    this.barCount = 28;
    this.barWidth = 4;
    this.barGap = 4;
    this.tealColor = '#168C83';
    this.activeColor = '#2DD4BF';

    this.resize();
  }

  resize() {
    if (!this.canvas) return;
    const rect = this.canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    this.canvas.width = (rect.width || 320) * dpr;
    this.canvas.height = (rect.height || 38) * dpr;
    this.ctx.scale(dpr, dpr);
    this.logicalWidth = rect.width || 320;
    this.logicalHeight = rect.height || 38;
  }

  draw(freqData) {
    if (!this.ctx) return;
    this.ctx.clearRect(0, 0, this.logicalWidth, this.logicalHeight);

    const totalWidth = this.barCount * (this.barWidth + this.barGap);
    const startX = Math.max(0, (this.logicalWidth - totalWidth) / 2);
    const centerY = this.logicalHeight / 2;

    const dataLen = freqData ? freqData.length : 0;
    const step = Math.max(1, Math.floor(dataLen / this.barCount));

    for (let i = 0; i < this.barCount; i++) {
      let val = 0;
      if (dataLen > 0) {
        val = freqData[i * step] || 0;
      }
      const normalized = val / 255;
      const barHeight = Math.max(4, normalized * (this.logicalHeight - 6));

      const x = startX + i * (this.barWidth + this.barGap);
      const y = centerY - barHeight / 2;

      this.ctx.fillStyle = normalized > 0.5 ? this.activeColor : this.tealColor;
      this.ctx.beginPath();
      if (this.ctx.roundRect) {
        this.ctx.roundRect(x, y, this.barWidth, barHeight, 2);
      } else {
        this.ctx.rect(x, y, this.barWidth, barHeight);
      }
      this.ctx.fill();
    }
  }

  clear() {
    if (!this.ctx) return;
    this.ctx.clearRect(0, 0, this.logicalWidth, this.logicalHeight);
  }
}
