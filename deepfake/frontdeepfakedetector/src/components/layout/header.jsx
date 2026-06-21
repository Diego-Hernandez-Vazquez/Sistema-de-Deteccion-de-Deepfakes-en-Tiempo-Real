import logo from "../../assets/img/deepfakeDeteectorV2.png"

function Header() {
  return (
    <header className="bg-white shadow-md sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex justify-between items-center">
          {/* Logo y nombre */}
          <div className="flex items-center space-x-3">
            <img src={logo} className="w-30" ></img>
          </div>
        </div>
      </div>
    </header>
  );
}

export default Header;
