
import { useState, useRef } from "react";
import "./ImageUpload.css";

const ImageUpload = ({
  selectedFile,
  onImageSelect,
  confidence,
  onConfidenceChange,
  onDetect,
  loading,
  error
}) => {

  const MAX_FILE_SIZE = 10 * 1024 *1024  // 10 MB

  const [isDragging, setIsDragging] = useState(false);

  const fileInputRef = useRef(null);

  const handleFile = (file) => {
    if (!file) return;

    const allowedTypes = [
      "image/jpeg",
      "image/png",
      "image/webp"
    ];  

    // Validate file format

    if (!allowedTypes.includes(file.type)) {
      alert("Please upload JPG, JPEG, PNG or WEBP images.");
      return;
    }

    // Validate file size

    if (file.size > MAX_FILE_SIZE) {
      alert("Image size must not exceed 10MB.")
      return;
    }


    onImageSelect(file);

    // if (onImageSelect) {
    //   onImageSelect(file);
    // }  
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    handleFile(file);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  return (
    <div className="upload-section p-3 rounded" style={{ backgroundColor: "rgb(246 246 246)" }}>

      {/* Section Heading */}
      <div className="upload-heading">
        <span>1.</span>
        <span>Upload Image</span>
      </div>

      {/* Upload Area */}
      <div
        className={`upload-box ${isDragging ? "drag-active" : ""}`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onClick={() => fileInputRef.current.click()}
      >
        <input
          type="file"
          ref={fileInputRef}
          accept=".jpg,.jpeg,.png,.webp"
          hidden
          onChange={(e) => {
            handleFile(e.target.files[0]);
            e.target.value = "";
          }}
          //New line
          onClick={(e) => e.stopPropagation()}
        />

        {selectedFile ? (
          <div className="file-selected">
            <div className="success-icon">✓</div>
            <h3>Image Selected Successfully</h3>
            <p>{selectedFile.name}</p>
            <span>Click to upload another image</span>
          </div>
        ) : (
          <>
            <div className="upload-icon">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="90"
                height="90"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.5"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M16 16l-4-4-4 4" />
                <path d="M12 12v9" />
                <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 4 16.3" />
              </svg>
            </div>

            <h3>Drag & Drop your image here</h3>
            <p>or click to browse</p>

            <div className="upload-divider"></div>

            <span className="supported-formats">
              Supported formats: JPG, JPEG, PNG, WEBP
            </span>
          </>
        )}
      </div>

      {/* Confidence Threshold */}
      <div className="confidence-section">

        <div className="confidence-label">
          <span className="slider-icon">☷</span>
          <span>Confidence Threshold</span>
        </div>

        <span className="confidence-value">
          {confidence}%
        </span>

        <input
          type="range"
          min="0"
          max="100"
          value={confidence}
          onChange={(e) => onConfidenceChange(Number(e.target.value))}
          className="confidence-slider"
        />

      </div>

      {/* Button */}
      <div className="mt-2 p-4">
        <button
          type="button"
          className="detection-btn rounded-pill"
          onClick={onDetect}
          disabled={loading || !selectedFile}
        >

          {loading ? (
              <>
                <span
                  className="spinner-border spinner-border-sm me-2"
                  role="status"
                  aria-hidden="true"
                ></span> Detecting...
              </>
            ) : (
              <>
                <i className="fa fa-search"></i>
                Detect Weeds
              </>
            )
          }

        </button>

        {/* Error */}

        {error && (
          <div className="alert alert-danger mt-3 mb-0" role="alert">
            <i className="fa-solid fa-circle-exclamation me-2"></i>
            {error}
          </div>
        )}

      </div>

    </div>
  );
};

export default ImageUpload;
