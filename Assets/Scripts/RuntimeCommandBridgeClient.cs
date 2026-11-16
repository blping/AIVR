
using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

[DisallowMultipleComponent]
public sealed class RuntimeCommandBridgeClient : MonoBehaviour
{
    [Header("Runtime Object Spawner")]
    [SerializeField] private RuntimeObjectSpawner spawner;

    [Header("Node.js Bridge")]
    [SerializeField] private string serverBaseUrl = "http://127.0.0.1:8765";

    [SerializeField, Min(0.05f)]
    private float pollIntervalSeconds = 0.2f;

    [SerializeField, Min(1)]
    private int requestTimeoutSeconds = 5;

    private Coroutine pollingCoroutine;
    private float nextWarningTime;

    private string BaseUrl =>
        string.IsNullOrWhiteSpace(serverBaseUrl)
            ? "http://127.0.0.1:8765"
            : serverBaseUrl.TrimEnd('/');

    private void Awake()
    {
        // Prefer a RuntimeObjectSpawner on the same GameObject.
        if (spawner == null)
            spawner = GetComponent<RuntimeObjectSpawner>();

        // Otherwise, find one in the active scene.
        if (spawner == null)
            spawner = FindFirstObjectByType<RuntimeObjectSpawner>();
    }

    private void OnEnable()
    {
        pollingCoroutine = StartCoroutine(PollLoop());
    }

    private void OnDisable()
    {
        if (pollingCoroutine != null)
        {
            StopCoroutine(pollingCoroutine);
            pollingCoroutine = null;
        }
    }

    private IEnumerator PollLoop()
    {
        WaitForSecondsRealtime wait =
            new WaitForSecondsRealtime(
                Mathf.Max(0.05f, pollIntervalSeconds));

        while (true)
        {
            if (spawner == null)
            {
                spawner = FindFirstObjectByType<RuntimeObjectSpawner>();

                if (spawner == null)
                {
                    LogWarningThrottled(
                        "RuntimeObjectSpawner was not found.");

                    yield return wait;
                    continue;
                }
            }

            using (UnityWebRequest request =
                   UnityWebRequest.Get(BaseUrl + "/runtime/next"))
            {
                request.timeout = requestTimeoutSeconds;

                yield return request.SendWebRequest();

                // 204 means there is currently no command.
                if (request.responseCode == 204)
                {
                    // Nothing to do.
                }
                else if (
                    request.result == UnityWebRequest.Result.Success &&
                    request.responseCode == 200)
                {
                    string json = request.downloadHandler.text;

                    RuntimeObjectSpawner.RuntimeCommand envelope = null;

                    try
                    {
                        envelope =
                            JsonUtility.FromJson<
                                RuntimeObjectSpawner.RuntimeCommand>(json);
                    }
                    catch (Exception exception)
                    {
                        Debug.LogError(
                            "[RuntimeCommandBridgeClient] " +
                            "Invalid command JSON: " + exception.Message,
                            this);
                    }

                    if (envelope == null ||
                        string.IsNullOrWhiteSpace(envelope.requestId))
                    {
                        Debug.LogError(
                            "[RuntimeCommandBridgeClient] " +
                            "Received an invalid command envelope.",
                            this);
                    }
                    else
                    {
                        // SubmitJson queues the command.
                        // RuntimeObjectSpawner executes it on Unity's main thread.
                        spawner.SubmitJson(json, OnCommandCompleted);
                    }
                }
                else
                {
                    LogWarningThrottled(
                        "Node.js request failed. HTTP " +
                        request.responseCode + ", " +
                        request.error);
                }
            }

            yield return wait;
        }
    }

    private void OnCommandCompleted(
        RuntimeObjectSpawner.RuntimeCommandResult result)
    {
        if (result == null)
        {
            Debug.LogError(
                "[RuntimeCommandBridgeClient] " +
                "Spawner returned a null result.",
                this);
            return;
        }

        if (!isActiveAndEnabled)
            return;

        string resultJson = JsonUtility.ToJson(result);
        StartCoroutine(PostResult(resultJson));
    }

    private IEnumerator PostResult(string json)
    {
        using (UnityWebRequest request =
               new UnityWebRequest(
                   BaseUrl + "/runtime/result",
                   UnityWebRequest.kHttpVerbPOST))
        {
            byte[] body = Encoding.UTF8.GetBytes(json);

            request.uploadHandler = new UploadHandlerRaw(body);
            request.downloadHandler = new DownloadHandlerBuffer();

            request.SetRequestHeader(
                "Content-Type",
                "application/json");

            request.timeout = requestTimeoutSeconds;

            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                Debug.LogError(
                    "[RuntimeCommandBridgeClient] " +
                    "Could not return command result to Node.js: " +
                    request.error,
                    this);
            }
        }
    }

    private void LogWarningThrottled(string message)
    {
        if (Time.realtimeSinceStartup < nextWarningTime)
            return;

        Debug.LogWarning(
            "[RuntimeCommandBridgeClient] " + message,
            this);

        nextWarningTime = Time.realtimeSinceStartup + 5f;
    }
}
