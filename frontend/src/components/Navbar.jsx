import { useState } from "react"
import "./Navbar.css"
import logo from '../assets/Verdant-logo.jpg'

function Navbar() {

    const [menuOpen, setMenuOpen] = useState(false);

    const toggleMenu = () => {
        setMenuOpen(!menuOpen);
    };


    return (
        <>
            {/* <nav className="navbar navbar-expand-lg navbar-light bg-light">
                <button className="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarTogglerDemo01" aria-controls="navbarTogglerDemo01" aria-expanded="false" aria-label="Toggle navigation">
                    <span className="navbar-toggler-icon"></span>
                </button>
                <div className="collapse navbar-collapse d-flex justify-content-between" id="navbarTogglerDemo01">

                    <div className="">
                        <img src={logo} style={{ width: '1.8rem', marginRight: '4px' }} alt="logo" />
                        <a href="#" className="navbar-brand fw-bold text-decoration-none text-reset underline-none" style={{ fontSize: '1.3rem' }}>AgroScan</a>
                    </div>

                    <ul className="navbar-nav mr-auto mt-2 mt-lg-0 d-flex gap-3">
                        <li className="nav-item d-flex align-items-center  border border-success rounded-pill">
                            <span className="dot" style={{margin: '2px'}}></span>
                            <span className="nav-link text-success" href="#" style={{padding: '5px', fontSize: '0.9rem'}}>Backend connected</span>
                        </li>
                        <li className="nav-item">
                            <span className="nav-link border border-dark rounded-pill" href="#" style={{padding: '5px', fontSize: '0.9rem'}}>YOLOv8 model</span>
                        </li>

                    </ul>
                </div>
            </nav> */}

            <nav className="app-navbar">
                <div className="navbar-inner">

                    {/* Brand */}
                    <a href="/" className="navbar-brand-custom">
                        <img src={logo} alt="" />
                        <span>AgroScan</span>
                    </a>

                    {/* Mobile Menu Button */}
                    <button
                        type="button"
                        className={`navbar-toggle ${menuOpen ? "is-open": ""}`}
                        onClick={toggleMenu}
                        aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
                        aria-expanded={menuOpen}
                        aria-controls="navbar-menu"
                    >
                        <span className="navbar-toggle-icon " ></span>
                    </button>

                    {/* Navigation item */}
                    <div
                        id="navbar-menu"
                        className={`navbar-menu ${menuOpen ? "is-open" : ""}`}
                    >
                        <div className="navbar-badges">
                            <span className="navbar-badge backend-badge">
                                <span className="navbar-status-dot"></span>
                                Backend API
                            </span>

                            <span className="navbar-badge">
                                YOLOv8 Model
                            </span>
                        </div>
                    </div>
                </div>
            </nav>
        </>
    );
}

export default Navbar;
