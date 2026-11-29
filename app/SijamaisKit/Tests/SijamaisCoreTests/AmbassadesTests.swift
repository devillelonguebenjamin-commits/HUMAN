import XCTest
@testable import SijamaisCore

final class AmbassadesTests: XCTestCase {
    func testContenu() throws {
        let a = try XCTUnwrap(Ambassades.integre)
        let toutes = a.pays.values.joined()
        XCTAssertGreaterThan(toutes.count, 250)
        XCTAssertFalse(toutes.contains { $0.nom.uppercased().contains("FERM") }, "les postes fermés sont écartés")
        for r in toutes {
            if let la = r.latitude, let lo = r.longitude { XCTAssertTrue((-90...90).contains(la) && (-180...180).contains(lo), r.nom) }
            XCTAssertFalse(r.nom.isEmpty)
            XCTAssertTrue(r.nom.hasPrefix("Ambassade") || r.nom.hasPrefix("Consulat") || r.nom.hasPrefix("Section consulaire"), r.nom)
        }
        XCTAssertGreaterThan(Double(toutes.filter(\.recoupee).count) / Double(toutes.count), 0.9, "presque tout vient des fiches actuelles")
        XCTAssertGreaterThan(Double(toutes.filter { $0.latitude != nil }.count) / Double(toutes.count), 0.8, "presque tout a une position")
    }

    func testOrdreEtProximite() throws {
        let a = try XCTUnwrap(Ambassades.integre)
        let maroc = a.representations("ma")
        XCTAssertEqual(maroc.first?.type, "ambassade")
        XCTAssertGreaterThan(maroc.count, 3)
        // Depuis la place Jemaa el-Fna, à Marrakech : le consulat de Marrakech est le plus proche.
        let p = a.plusProches(latitude: 31.6258, longitude: -7.9891)
        XCTAssertEqual(p.first?.representation.ville, "Marrakech")
        XCTAssertLessThan(p.first?.km ?? 99, 5)
        let adresse = try XCTUnwrap(a.pays.values.joined().first { $0.positionApprochee })
        XCTAssertTrue(adresse.destinationPlans.contains(adresse.ville), "position douteuse : itinéraire par l'adresse")
        XCTAssertEqual(Ambassades.Representation.composer("+212 5 24 38 82 00"), "+212524388200")
    }
}
