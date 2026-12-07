using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using GLTFast;
using UnityEngine;
using UnityEngine.Networking;

namespace BcCave
{
    public sealed class Level6SceneLoader : MonoBehaviour
    {
        [SerializeField] private string manifestUrl = "http://127.0.0.1:8765/scene/scene.json";
        [SerializeField] private Transform viewerRoot;

        [Serializable] private sealed class Manifest { public int schemaVersion; public Layer[] layers; public Views viewpoints; }
        [Serializable] private sealed class Layer { public string name; public string url; public bool initial; }
        [Serializable] private sealed class Views { public View overview; public View walkthrough; }
        [Serializable] private sealed class View { public float[] position; public float[] target; }

        private readonly List<GltfImport> imports = new();
        private readonly CancellationTokenSource cancellation = new();

        private async void Start()
        {
            var token = cancellation.Token;
            try { await OpenScene(token); }
            catch (OperationCanceledException) { }
            catch (Exception error) { if (!token.IsCancellationRequested) Debug.LogError($"BC CAVE: {error.Message}", this); }
        }

        private async Task OpenScene(CancellationToken token)
        {
            var baseUri = new Uri(manifestUrl);
            using var request = UnityWebRequest.Get(baseUri);
            var download = request.SendWebRequest();
            while (!download.isDone)
            {
                token.ThrowIfCancellationRequested();
                await Task.Yield();
            }
            token.ThrowIfCancellationRequested();
            if (request.result != UnityWebRequest.Result.Success) throw new InvalidOperationException(request.error);
            var manifest = JsonUtility.FromJson<Manifest>(request.downloadHandler.text);
            if (manifest == null || manifest.schemaVersion != 1 || manifest.layers == null)
                throw new InvalidOperationException("Unsupported BC CAVE scene.");

            foreach (var layer in manifest.layers)
            {
                if (!layer.initial) continue;
                var importer = new GltfImport();
                imports.Add(importer);
                if (!await importer.Load(new Uri(baseUri, layer.url), cancellationToken: token))
                    throw new InvalidOperationException($"Could not load {layer.name}.");
                token.ThrowIfCancellationRequested();
                var container = new GameObject(layer.name);
                container.transform.SetParent(transform, false);
                if (!await importer.InstantiateMainSceneAsync(container.transform, token))
                    throw new InvalidOperationException($"Could not instantiate {layer.name}.");
            }

            var view = manifest.viewpoints?.walkthrough;
            if (viewerRoot != null && view?.position?.Length == 3 && view.target?.Length == 3)
            {
                var position = ToUnity(view.position);
                var direction = ToUnity(view.target) - position;
                direction.y = 0;
                viewerRoot.SetPositionAndRotation(transform.TransformPoint(position),
                    transform.rotation * Quaternion.LookRotation(direction, Vector3.up));
            }
        }

        // Unity glTFast converts glTF's right-handed metre coordinates by mirroring X.
        private static Vector3 ToUnity(float[] point) => new(-point[0], point[1], point[2]);

        private void OnDestroy()
        {
            cancellation.Cancel();
            foreach (var importer in imports) importer.Dispose();
            cancellation.Dispose();
        }
    }
}
