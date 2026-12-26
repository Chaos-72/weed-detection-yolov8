import { useState, useEffect } from 'react'


import Navbar from './components/Navbar'
import Hero from './components/Hero'
import './App.css'
import ImageUpload from './components/ImageUpload'
import ImageCard from './components/ImageCard'
import DetectionSummary from './components/DetectionSummary'
import DetectionDetails from './components/DetectionDetails'

function App() {

    const [selectedFile, setSelectedFile] = useState(null);
    const [confidence, setConfidence] = useState(50);

    const [detectionResult, setDetectionResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [originalImage, setOriginalImage] = useState(null);

    const handleDownload = () => {
        if (!annotatedImage) return;

        const link = document.createElement("a");

        link.href = annotatedImage;
        link.download = `weed-detection-${Date.now()}.jpg`;

        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }


    useEffect(() => {
        if (!selectedFile) {
            setOriginalImage(null);
            return;
        }

        const imageUrl = URL.createObjectURL(selectedFile);

        setOriginalImage(imageUrl);

        return () => {
            URL.revokeObjectURL(imageUrl);
        };

    }, [selectedFile]);

    const annotatedImage = detectionResult
        ? `data:image/jpeg;base64,${detectionResult.annotated_image_base64}`
        : null;


    const handleImageSelect = (file) => {
        setSelectedFile(file);
        setDetectionResult(null);
        setError(null);
    };


    // Frontend to backend connection and communication

    const handleDetect = async () => {
        if (!selectedFile) {
            setError("Please select an image first!");
            return;
        }

        setLoading(true);
        setError(null);
        setDetectionResult(null);

        try {
            const formData = new FormData();

            formData.append('file', selectedFile);
            formData.append('threshold', confidence / 100);

            const response = await fetch(
                `${import.meta.env.VITE_API_BASE_URL}/detect-image`,
                {
                    method: 'POST',
                    body: formData
                }
            );

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || "Detection failed.");
            }

            const data = await response.json();

            setDetectionResult(data);

        } catch (err) {
            console.error("Detection error: ", err);
            setError(err.message || "Unable to connect to the backend.");
        } finally {
            setLoading(false);
        }
    };





    return (
        <>
            <Navbar />
            <Hero />
            <section className="workspace-layout mt-4">
                <ImageUpload
                    selectedFile={selectedFile}
                    onImageSelect={handleImageSelect}
                    confidence={confidence}
                    onConfidenceChange={setConfidence}
                    onDetect={handleDetect}
                    loading={loading}
                    error={error}
                />

                <ImageCard
                    title="Input Image"
                    alt="Original upload image"
                    image={originalImage}
                />

                <ImageCard
                    title="Detection Result"
                    alt="AI annotated detection result"
                    image={annotatedImage}
                />

            </section>
            <DetectionSummary detectionResult={detectionResult} />

            <DetectionDetails detectionResult={detectionResult} />

            {detectionResult && (
                <div className="text-center my-4">
                    <button
                        type="button"
                        className="btn btn-success rounded-pill px-4"
                        onClick={handleDownload}
                    >
                        <i className="fa-solid fa-download me-2"></i>
                        Download Annotated Image
                    </button>
                </div>
            )}
        </>
    )
}

export default App;
