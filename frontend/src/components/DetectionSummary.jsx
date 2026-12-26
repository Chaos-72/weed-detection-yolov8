

function DetectionSummary({ detectionResult }) {

    // Extract detection safely

    const detections = Array.isArray(detectionResult?.detections) ? detectionResult.detections : [];

    const hasResult = detectionResult !== null;

    // Calculate total detection
    const totalDetections = detections.length;

    // count weeds
    const weedCount = detections.filter(
        (item) => item.class_name.toLowerCase() === "weeds"
    ).length

    // count crops
    const cropCount = detections.filter(
        (item) => item.class_name.toLowerCase() === "crop"
    ).length;


    // calcuate average confidence
    const averageConfidence = totalDetections > 0
        ? (
            detections.reduce(
                (total, item) => total + item.confidence,
                0
            ) / totalDetections
        ) * 100
        : null



    return (

        <>
            <div className="my-4 py-3" style={{ backgroundColor: 'whitesmoke' }}>
                <div
                    className="detection-summary-heading d-flex gap-1 px-3 fs-5 -success fw-bold fs-5 align-items-center"
                >
                    <i
                        style={{ color: '#064e35', fontSize: '1.5rem', marginBottom: '0.9rem' }}
                        className="fa-solid fa-square-poll-vertical"
                    ></i>
                    <p>Detection Summary</p>
                </div>

                <div className="row mx-2 g-3">

                    {/* Total Objects */}   

                    <div className="col-6 col-lg-3 mt-2 "
                    >
                        <div className="d-flex gap-1 p-2 rounded-3 align-items-center" style={{ backgroundColor: "#ebebeb" }}>
                            <div style={{ backgroundColor: 'rgb(232 245 233)' }} className="p-2 rounded-3">
                                <i style={{ fontSize: '1.5rem' }} className="fa-solid fa-leaf text-success "></i>
                            </div>

                            <div className="">
                                <p className='fw-bold fs-5  text-left'>
                                    {hasResult ? totalDetections : "0"}
                                </p>
                                <p className="text-muted fw-bold ">Total Objects</p>
                            </div>
                        </div>
                    </div>

                    {/* Weeds Detected */}

                    <div className="col-6 col-lg-3 mt-2 " >
                        <div className="d-flex gap-1 p-2 rounded-3 align-items-center" style={{ backgroundColor: "#ebebeb" }}>
                            <div style={{ backgroundColor: 'rgb(232 245 233)' }} className="p-2 rounded-3">
                                <i style={{ fontSize: '1.5rem' }} className="fa-solid fa-seedling text-success"></i>
                            </div>

                            <div className="">
                                <p className='fw-bold fs-5  text-left'>
                                    {hasResult ? weedCount : "0"}
                                </p>
                                <p className="text-muted fw-bold ">Weeds Detected</p>
                            </div>

                        </div>

                    </div>

                    {/* Crop Detected */}

                    <div className="col-6 col-lg-3 mt-2 " >
                        <div className="d-flex gap-1 p-2 rounded-3 align-items-center" style={{ backgroundColor: "#ebebeb" }} >
                            <div style={{ backgroundColor: 'rgb(232 245 233)' }} className="p-2 rounded-3">
                                <i style={{ fontSize: '1.5rem' }} className="fa-solid fa-seedling text-success"></i>
                            </div>
                            <div className="">
                                <p className='fw-bold fs-5  text-left'>
                                    {hasResult ? cropCount : "0"}
                                </p>
                                <p className="text-muted fw-bold ">Crops Detected</p>
                            </div>
                        </div>
                    </div>

                    {/*  */}

                    <div className="col-6 col-lg-3 mt-2 " >
                        <div className="d-flex gap-1 p-2 rounded-3 align-items-center" style={{ backgroundColor: "#ebebeb" }}>
                            <div style={{ backgroundColor: 'rgb(232 245 233)' }} className="p-2 rounded-3">
                                <i style={{ fontSize: '1.5rem' }} className="fa-solid fa-shield text-success"></i>

                            </div>
                            <div className="">
                                <p className='fw-bold fs-5  text-left'>
                                    {
                                        averageConfidence !== null
                                            ? `${averageConfidence.toFixed(2)}%`
                                            : "-"
                                    }
                                </p>
                                <p className="text-muted fw-bold ">Avg. Confidence</p>
                            </div>
                        </div>
                    </div>

                </div>
            </div>
        </>
    );
}

export default DetectionSummary;