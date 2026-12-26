
function DetectionDetails({ detectionResult }) {

    const detections = Array.isArray(detectionResult?.detections)
        ? detectionResult.detections
        : [];

    return (
        <div className="detection-details container-fluid my-4 p-3 rounded"
            style={{ backgroundColor: "rgb(246 246 246)" }}>

            <div className="d-flex gap-2 align-items-center mb-3">
                <i
                    className="fa-solid fa-list-check"
                    style={{ color: "#064e35", fontSize: "1.5rem" }}
                ></i>

                <h5 className="fw-bold mb-0">Detection Details</h5>
            </div>

            {!detectionResult ? (

                <p className="text-muted mb-0">
                    Run detection to view individual detection results.
                </p>

            ) : detections.length === 0 ? (

                <div className="alert alert-info mb-0">
                    No objects detected at the selected confidence threshold.
                </div>

            ) : (

                <div className="table-responsive">
                    <table className="table table-hover align-middle mb-0">

                        <thead className="table-light">
                            <tr>
                                <th>Object</th>
                                <th>Class</th>
                                <th>Confidence</th>
                                <th>Bounding Box (x1, y1, x2, y2)</th>
                            </tr>
                        </thead>

                        <tbody>
                            {detections.map((item, index) => (

                                <tr key={`${item.class_id}-${index}`}>

                                    <td>{index + 1}</td>

                                    <td>
                                        <span className={`badge ${
                                            item.class_name?.toLowerCase() === "weeds"
                                                ? "text-bg-danger"
                                                : item.class_name?.toLowerCase() === "crop"
                                                ? "text-bg-success"
                                                : "text-bg-secondary"
                                        }`}>
                                            {item.class_name || "Unknown"}
                                        </span>
                                    </td>

                                    <td>
                                        {Number.isFinite(item.confidence)
                                            ? `${(item.confidence * 100).toFixed(2)}%`
                                            : "N/A"}
                                    </td>

                                    <td className="bbox-cell">
                                        {Array.isArray(item.bbox)
                                            ? `[${item.bbox.join(", ")}]`
                                            : "N/A"}
                                    </td>

                                </tr>

                            ))}
                        </tbody>

                    </table>
                </div>

            )}

        </div>
    );
}

export default DetectionDetails;
