import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import 'main.dart' show apiUrl;


class RecherchePage extends StatefulWidget {
  const RecherchePage({super.key});

  @override
  State<RecherchePage> createState() => _RecherchePageState();
}

class _RecherchePageState extends State<RecherchePage> {
  List<dynamic> _resultats = [];
  List<String> _categories = [];
  String _categorie = '';
  String _requete = '';
  bool _chargement = false;
  String? _erreur;

  @override
  void initState() {
    super.initState();
    http.get(Uri.parse('$apiUrl/api/categories')).then((reponse) {
      if (mounted && reponse.statusCode == 200) {
        setState(() =>
            _categories = List<String>.from(jsonDecode(reponse.body)));
      }
    }).catchError((_) {});
  }

  Future<void> _rechercher(String q) async {
    if (q.trim().isEmpty) return;
    _requete = q;
    setState(() {
      _chargement = true;
      _erreur = null;
    });
    try {
      final url = Uri.parse('$apiUrl/api/recherche').replace(queryParameters: {'q': q, 'category': _categorie, 'k': '5'});
      final reponse = await http.get(url).timeout(const Duration(seconds: 15));
      if (reponse.statusCode != 200) throw Exception(reponse.statusCode);
      final liste = jsonDecode(utf8.decode(reponse.bodyBytes)) as List<dynamic>;
      if (!mounted) return;
      setState(() => _resultats = liste);
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _resultats = [];
        _erreur = 'Le serveur de recherche ne répond pas.';
      });
    } finally {
      if (mounted) setState(() => _chargement = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Recherche de produits')),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: TextField(
              textInputAction: TextInputAction.search,
              decoration: const InputDecoration(
                hintText: 'Ex. : chaussures pour courir',
                prefixIcon: Icon(Icons.search),
                border: OutlineInputBorder(),
              ),
              onSubmitted: _rechercher,
            ),
          ),
          DropdownButton<String>(
            value: _categorie,
            items: [
              const DropdownMenuItem(
                  value: '', child: Text('Toutes les catégories')),
              for (final nom in _categories)
                DropdownMenuItem(
                    value: nom, child: Text(nom.replaceAll('_', ' '))),
            ],
            onChanged: (valeur) {
              setState(() => _categorie = valeur ?? '');
              _rechercher(_requete);
            },
          ),
          if (_chargement) const LinearProgressIndicator(),
          if (_erreur != null) Text(_erreur!),
          Expanded(
            child: ListView.builder(
              itemCount: _resultats.length,
              itemBuilder: (context, i) {
                final r = _resultats[i] as Map<String, dynamic>;
                return ListTile(
                  leading: Image.network('$apiUrl${r['imageUrl']}',
                      width: 64, height: 64, fit: BoxFit.contain),
                  title: Text(r['nom'] as String),
                  subtitle: Text((r['description'] as String).replaceAll('_', ' ')),
                  trailing: Text((r['score'] as num).toStringAsFixed(3)),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
