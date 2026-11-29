import Foundation

/// Ambassades et consulats de France (mode Voyage, 29/11/2026).
/// Source : ministère de l'Europe et des Affaires étrangères (data.gouv.fr, Licence Ouverte), recoupé avec
/// les fiches actuelles de diplomatie.gouv.fr (outils/construire_ambassades.py). Les postes fermés sont écartés.
/// La carte hors ligne ne couvre que la France : à l'étranger, la liste est triée par distance et s'ouvre dans Plans.
public struct Ambassades: Decodable, Sendable {
    public struct Representation: Decodable, Sendable, Hashable, Identifiable {
        public let nom: String
        public let type: String
        public let adresse: String
        public let ville: String
        public let telephone: String
        /// Vrai si ce téléphone figure sur la fiche actuelle du pays.
        public let telephoneVerifie: Bool
        /// Permanence d'urgence (nuits, fins de semaine), quand elle est publiée.
        public let urgence: String
        public let courriel: String
        public let site: String
        /// Position GPS (fichier du ministère de 2020) ; absente si le poste n'y figurait pas.
        public let latitude: Double?
        public let longitude: Double?
        /// Vrai si l'adresse a changé depuis 2020 : la position est indicative, l'itinéraire se fait par l'adresse.
        public let positionApprochee: Bool
        /// Faux si la fiche actuelle du pays n'a pas pu être consultée (données de 2020 seulement).
        public let recoupee: Bool

        public var id: String { "\(nom)|\(ville)" }

        /// Recherche à donner à Plans : l'adresse si la position est douteuse, sinon les coordonnées.
        public var destinationPlans: String {
            if let latitude, let longitude, !positionApprochee { return "\(latitude),\(longitude)" }
            return [nom, adresse, ville].filter { !$0.isEmpty }.joined(separator: ", ")
        }

        /// Numéro à composer, sans espaces ni ponctuation.
        public static func composer(_ t: String) -> String { t.filter { $0.isNumber || $0 == "+" } }

        /// Distance en kilomètres depuis une position (formule de haversine).
        public func distance(latitude la: Double, longitude lo: Double) -> Double? {
            guard let latitude, let longitude else { return nil }
            let r = 6371.0
            let p1 = la * .pi / 180, p2 = latitude * .pi / 180
            let dp = (latitude - la) * .pi / 180, dl = (longitude - lo) * .pi / 180
            let h = sin(dp / 2) * sin(dp / 2) + cos(p1) * cos(p2) * sin(dl / 2) * sin(dl / 2)
            return 2 * r * asin(min(1, sqrt(h)))
        }
    }

    public let version: String
    public let source: String
    public let pays: [String: [Representation]]

    public static let integre: Ambassades? = {
        guard let u = Bundle.module.url(forResource: "ambassades", withExtension: "json"), let d = try? Data(contentsOf: u) else { return nil }
        return try? JSONDecoder().decode(Ambassades.self, from: d)
    }()

    /// Représentations d'un pays : l'ambassade d'abord, puis les consulats, par ordre alphabétique de ville.
    public func representations(_ code: String) -> [Representation] {
        (pays[code.uppercased()] ?? []).sorted {
            ($0.type == "ambassade" ? 0 : 1, $0.ville) < ($1.type == "ambassade" ? 0 : 1, $1.ville)
        }
    }

    /// Les représentations les plus proches d'une position, tous pays confondus.
    public func plusProches(latitude: Double, longitude: Double, nombre: Int = 3) -> [(representation: Representation, km: Double)] {
        pays.values.joined()
            .compactMap { r in r.distance(latitude: latitude, longitude: longitude).map { (representation: r, km: $0) } }
            .sorted { $0.km < $1.km }
            .prefix(nombre).map { $0 }
    }
}
