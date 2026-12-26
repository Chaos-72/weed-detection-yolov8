import './ImageCard.css'

function ImageCard({ title, alt, image }) {
    return (

        <>
            <div className="image-card rounded">
                <div className=" mx-4 my-1 d-flex gap-1 align-items-center fs-5"
                    style={{ textAlign: '' }}
                >
                    <i
                        style={{ fontSize: '1.5rem', color: '#064e35' }}
                        className="fa-solid fa-image"
                    ></i>

                    <p className="fw-bold" >{title}</p>

                </div>
                {image ?
                    (
                        <img
                            src={image}
                            alt={alt || title}
                            // style={{ borderRadius: '3%', border: '0px solid green', width: '90%', height: '90%' }} 
                            className="image-card-preview"
                        />
                    ) : (
                        <div className="image-placeholder">
                            <p>No mage available.</p>
                        </div>
                    )
                }

            </div>
        </>
    );
}

export default ImageCard;