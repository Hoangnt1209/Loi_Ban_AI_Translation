/* global AudioWorkletProcessor, registerProcessor */

class MongLinkCapture extends AudioWorkletProcessor {
  constructor() {
    super();
    this.buffer = new Float32Array(4096);
    this.used = 0;
    this.flushed = false;
    this.port.onmessage = () => {
      this.flushed = true;
      if (this.used) this.send(this.buffer.slice(0, this.used));
      this.port.postMessage(null);
    };
  }

  send(samples) {
    this.port.postMessage(samples, [samples.buffer]);
  }

  process(inputs) {
    const input = inputs[0]?.[0];
    if (this.flushed || !input) return true;
    let offset = 0;
    while (offset < input.length) {
      const count = Math.min(input.length - offset, this.buffer.length - this.used);
      this.buffer.set(input.subarray(offset, offset + count), this.used);
      this.used += count;
      offset += count;
      if (this.used === this.buffer.length) {
        this.send(this.buffer);
        this.buffer = new Float32Array(4096);
        this.used = 0;
      }
    }
    return true;
  }
}

registerProcessor('monglink-capture', MongLinkCapture);
