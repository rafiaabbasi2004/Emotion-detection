// src/services/api.js - API service for backend communication
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

// Do not set a fixed Content-Type header here — leave it to the browser
// so the multipart boundary is added automatically for FormData requests.
const api = axios.create({
  baseURL: API_BASE_URL,
});

export const healthCheck = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Health check failed:', error);
    throw error;
  }
};

export const detectImageEmotion = async (imageFile) => {
  try {
    const formData = new FormData();
    // Ensure a filename is provided in the multipart payload; if missing, provide a fallback
    const filename = imageFile && imageFile.name ? imageFile.name : `upload_${Date.now()}.png`;
    formData.append('image', imageFile, filename);

    // Temporary debug: log FormData keys/values (file objects will show as File)
    try {
      for (const pair of formData.entries()) {
        // eslint-disable-next-line no-console
        console.log('[DEBUG] FormData entry:', pair[0], pair[1]);
      }
    } catch (fdErr) {
      // ignore logging errors
    }

    const response = await api.post('/api/detect-image', formData);
    return response.data;
  } catch (error) {
    console.error('Image detection failed:', error);
    throw error;
  }
};

export const detectVideoEmotion = async (videoFile, onProgress) => {
  try {
    const formData = new FormData();
    formData.append('video', videoFile);

    const response = await api.post('/api/detect-video', formData, {
      onUploadProgress: (progressEvent) => {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        if (onProgress) {
          onProgress(percentCompleted);
        }
      },
    });
    return response.data;
  } catch (error) {
    console.error('Video detection failed:', error);
    throw error;
  }
};

export const downloadVideo = (filename) => {
  const url = `${API_BASE_URL}/api/download-video/${filename}`;
  window.open(url, '_blank');
};

export const isVideoAvailable = async (filename) => {
  try {
    // Use HEAD to check availability without downloading the file
    const resp = await api.head(`/api/video/${filename}`);
    return resp.status === 200;
  } catch (err) {
    return false;
  }
};

export default api;
