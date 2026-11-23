import React, {useEffect, useRef, useState} from 'react';
import {api} from './shared.jsx';

function cameraError(error) {
  switch (error.name) {
    case 'NotAllowedError':
    case 'SecurityError':
      return 'Izinkan kamera pada pengaturan situs browser, lalu kirim formulir kembali.';
    case 'NotReadableError':
    case 'AbortError':
      return 'Kamera tidak dapat dibuka. Tutup aplikasi lain yang memakainya dan periksa pengaturan privasi kamera.';
    case 'NotFoundError':
      return 'Kamera tidak ditemukan. Sambungkan webcam, lalu coba lagi.';
    default:
      return error.message;
  }
}

export default function FaceCamera({challenge, enrolling, onDone, onExit}) {
  const videoRef = useRef(null);
  const cancelRef = useRef(null);
  const [count, setCount] = useState(0);
  const [preview, setPreview] = useState(false);

  useEffect(() => {
    const verificationId = challenge.verification_id;
    const video = videoRef.current;
    const canvas = document.createElement('canvas');
    const context = canvas.getContext('2d', {alpha: false});
    const controller = new AbortController();
    let stream;
    let timer;
    let nextFrame;
    let stopped = false;
    let sentFrame = false;

    function stopTracks(media) {
      media?.getTracks().forEach(track => track.stop());
    }

    function stop(completed = false) {
      if (stopped) return;
      stopped = true;
      clearTimeout(timer);
      clearTimeout(nextFrame);
      controller.abort();
      stopTracks(stream);
      video.srcObject = null;
      if (!completed) {
        api('/verification', {method: 'DELETE', verificationId, keepalive: true}).catch(() => {});
      }
    }

    function exit(message = '') {
      if (stopped) return;
      stop();
      onExit(message);
    }

    function armTimeout(seconds) {
      clearTimeout(timer);
      timer = setTimeout(() => exit('Waktu verifikasi habis. Mulai kembali dari formulir.'), seconds * 1000);
    }

    async function sendFrame() {
      if (stopped) return;
      try {
        if (video.readyState >= 2 && video.videoWidth && video.videoHeight) {
          const scale = Math.min(1, 768 / Math.max(video.videoWidth, video.videoHeight));
          canvas.width = Math.round(video.videoWidth * scale);
          canvas.height = Math.round(video.videoHeight * scale);
          context.drawImage(video, 0, 0, canvas.width, canvas.height);
          const body = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', 0.8));
          if (stopped) return;
          if (!body) throw new Error('Frame kamera gagal dibaca. Coba lagi.');
          if (!sentFrame) {
            sentFrame = true;
            armTimeout(challenge.capture_timeout);
          }
          const result = await api('/verification/frame', {
            method: 'POST', body, verificationId, signal: controller.signal,
          });
          if (stopped) return;
          if (result.done) {
            stop(true);
            onDone(result);
            return;
          }
          setCount(result.count);
          armTimeout(result.expires_in);
        }
        nextFrame = setTimeout(sendFrame, 320);
      } catch (error) {
        exit(error.message);
      }
    }

    async function start() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) {
          throw new Error('Buka MediLock lewat localhost atau 127.0.0.1 di browser yang mendukung kamera.');
        }
        stream = await navigator.mediaDevices.getUserMedia({
          video: {width: {ideal: 640}, height: {ideal: 480}, facingMode: 'user'}, audio: false,
        });
        if (stopped) {
          stopTracks(stream);
          return;
        }
        stream.getVideoTracks().forEach(track => track.addEventListener('ended', () => {
          exit('Kamera terputus. Sambungkan webcam dan coba lagi.');
        }, {once: true}));
        video.srcObject = stream;
        await video.play();
        if (stopped) return;
        setPreview(true);
        sendFrame();
      } catch (error) {
        exit(cameraError(error));
      }
    }

    const leavePage = () => exit('Verifikasi dihentikan. Mulai kembali dari formulir.');
    cancelRef.current = () => exit();
    window.addEventListener('pagehide', leavePage);
    armTimeout(challenge.expires_in);
    start();
    return () => {
      window.removeEventListener('pagehide', leavePage);
      stop();
    };
  }, [challenge, onDone, onExit]);

  return <div className="face-camera">
    <p>{preview ? 'Posisikan satu wajah di tengah bingkai dengan cahaya yang cukup.' : 'Izinkan akses kamera untuk melanjutkan.'}</p>
    <div className="face-preview">
      <video ref={videoRef} muted playsInline aria-label="Pratinjau kamera"/>
      {preview && <div className="face-guide" aria-hidden="true"/>}
    </div>
    <label className="face-progress">
      <span>{enrolling ? 'Sampel wajah' : 'Kecocokan wajah'} <strong>{count}/{challenge.target}</strong></span>
      <progress value={count} max={challenge.target}/>
    </label>
    <button type="button" onClick={() => cancelRef.current?.()}>Batal</button>
  </div>;
}
