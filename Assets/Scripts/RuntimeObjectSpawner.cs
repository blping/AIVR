using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Runtime command gateway. This component is the Unity-side API for
/// a transport adapter (for example, a future MCP server/bridge). It deliberately
/// does not open a network socket or execute arbitrary code.
/// </summary>
public sealed class RuntimeObjectSpawner : MonoBehaviour
{
    [SerializeField] private bool persistAcrossScenes;

    private readonly Queue<PendingCommand> pending = new Queue<PendingCommand>();
    private RuntimeCommandRouter router;

    /// <summary>Raised on Unity's main thread after each submitted command is handled.</summary>
    public event Action<RuntimeCommandResult> CommandCompleted;

    [Serializable]
    public sealed class RuntimeCommand
    {
        public string requestId;
        public string command;
        // JSON object encoded as a string to keep the envelope compatible with JsonUtility.
        public string argumentsJson = "{}";
    }

    [Serializable]
    public sealed class RuntimeCommandResult
    {
        public string requestId;
        public bool success;
        public string code;
        public string message;
        public string dataJson = "{}";
    }

    [Serializable]
    private sealed class CreatePrimitiveArguments
    {
        public string primitive = "Cube";
        public string name = "RuntimeCube";
        public bool inFrontOfCamera = true;
        public float distance = 3f;
        public float positionX;
        public float positionY;
        public float positionZ;
        public float rotationX;
        public float rotationY;
        public float rotationZ;
        public float scaleX = 1f;
        public float scaleY = 1f;
        public float scaleZ = 1f;
    }

    [Serializable]
    private sealed class CreatedObjectData
    {
        public string name;
        public string entityId;
        public string primitive;
        public Vector3 position;
        public Vector3 rotationEuler;
        public Vector3 scale;
    }

    private sealed class PendingCommand
    {
        public string rawJson;
        public RuntimeCommandResult forcedResult;
        public Action<RuntimeCommandResult> callback;
    }

    private void Awake()
    {
        if (persistAcrossScenes) DontDestroyOnLoad(gameObject);

        router = new RuntimeCommandRouter();
        router.Register("system.ping", HandlePing);
        router.Register("system.capabilities", HandleCapabilities);
        router.Register("scene.createCube", HandleCreateCube);
        router.Register("scene.createPrimitive", HandleCreatePrimitive);
    }

    private void Update()
    {
        // All handlers run on Unity's main thread. This also makes it safe for a
        // future socket/MCP adapter to enqueue requests from a background thread.
        while (true)
        {
            PendingCommand item;
            lock (pending)
            {
                if (pending.Count == 0) break;
                item = pending.Dequeue();
            }

            RuntimeCommandResult result = item.forcedResult ?? ParseAndRoute(item.rawJson);
            try { CommandCompleted?.Invoke(result); }
            catch (Exception exception) { Debug.LogException(exception, this); }
            try { item.callback?.Invoke(result); }
            catch (Exception exception) { Debug.LogException(exception, this); }
        }
    }

    /// <summary>
    /// Submit a JSON envelope: {"requestId":"...","command":"system.ping","argumentsJson":"{}"}.
    /// May be called from any thread; parsing, handling, and completion happen on the main thread.
    /// </summary>
    public bool SubmitJson(string json, Action<RuntimeCommandResult> callback = null)
    {
        lock (pending) pending.Enqueue(new PendingCommand { rawJson = json, callback = callback });
        return true;
    }

    private RuntimeCommandResult ParseAndRoute(string json)
    {
        RuntimeCommand command;
        try { command = JsonUtility.FromJson<RuntimeCommand>(json); }
        catch (Exception exception)
        {
            return InvalidResult(string.Empty, "invalid_json", "Could not parse command envelope: " + exception.Message);
        }
        if (command == null)
            return InvalidResult(string.Empty, "invalid_envelope", "Command envelope is empty or invalid.");
        return router.Route(command);
    }

    private static RuntimeCommandResult InvalidResult(string requestId, string code, string message)
    {
        return new RuntimeCommandResult
        {
            requestId = requestId,
            success = false,
            code = code,
            message = message,
            dataJson = "{}"
        };
    }

    private RuntimeCommandResult HandlePing(RuntimeCommand command)
    {
        return Success(command, "Runtime gateway is ready.", "{\"status\":\"ready\"}");
    }

    private RuntimeCommandResult HandleCapabilities(RuntimeCommand command)
    {
        return Success(command, "Available runtime commands returned.",
            "{\"commands\":[\"system.ping\",\"system.capabilities\",\"scene.createCube\",\"scene.createPrimitive\"],\"phase\":2}");
    }

    private RuntimeCommandResult HandleCreateCube(RuntimeCommand command)
    {
        CreatePrimitiveArguments arguments = ParseCreateArguments(command, true, out RuntimeCommandResult error);
        if (error != null) return error;
        return CreatePrimitive(command, arguments, PrimitiveType.Cube);
    }

    private RuntimeCommandResult HandleCreatePrimitive(RuntimeCommand command)
    {
        CreatePrimitiveArguments arguments = ParseCreateArguments(command, false, out RuntimeCommandResult error);
        if (error != null) return error;

        if (!Enum.TryParse(arguments.primitive, true, out PrimitiveType primitive) ||
            !Enum.IsDefined(typeof(PrimitiveType), primitive))
        {
            return Failure(command, "invalid_primitive", "primitive must be Cube, Sphere, Capsule, Cylinder, Plane, or Quad.");
        }
        return CreatePrimitive(command, arguments, primitive);
    }

    private static CreatePrimitiveArguments ParseCreateArguments(RuntimeCommand command, bool forceCube, out RuntimeCommandResult error)
    {
        error = null;
        CreatePrimitiveArguments arguments;
        try { arguments = JsonUtility.FromJson<CreatePrimitiveArguments>(command.argumentsJson); }
        catch (Exception exception)
        {
            error = Failure(command, "invalid_arguments", "Could not parse create arguments: " + exception.Message);
            return null;
        }
        if (arguments == null)
        {
            error = Failure(command, "invalid_arguments", "Create arguments must be a JSON object.");
            return null;
        }
        if (forceCube) arguments.primitive = "Cube";
        if (string.IsNullOrWhiteSpace(arguments.name))
        {
            error = Failure(command, "invalid_name", "name cannot be empty.");
            return null;
        }

        float[] values = { arguments.positionX, arguments.positionY, arguments.positionZ,
            arguments.rotationX, arguments.rotationY, arguments.rotationZ,
            arguments.scaleX, arguments.scaleY, arguments.scaleZ, arguments.distance };
        foreach (float value in values)
        {
            if (float.IsNaN(value) || float.IsInfinity(value))
            {
                error = Failure(command, "invalid_transform", "Position, rotation, and scale values must be finite numbers.");
                return null;
            }
        }
        if (arguments.scaleX <= 0f || arguments.scaleY <= 0f || arguments.scaleZ <= 0f)
        {
            error = Failure(command, "invalid_scale", "Scale components must be greater than zero.");
            return null;
        }
        if (arguments.inFrontOfCamera && arguments.distance <= 0f)
        {
            error = Failure(command, "invalid_distance", "distance must be greater than zero when inFrontOfCamera is enabled.");
            return null;
        }
        return arguments;
    }

    private static RuntimeCommandResult CreatePrimitive(RuntimeCommand command, CreatePrimitiveArguments arguments, PrimitiveType primitive)
    {
        Vector3 position = new Vector3(arguments.positionX, arguments.positionY, arguments.positionZ);
        Vector3 rotation = new Vector3(arguments.rotationX, arguments.rotationY, arguments.rotationZ);
        Vector3 scale = new Vector3(arguments.scaleX, arguments.scaleY, arguments.scaleZ);
        if (arguments.inFrontOfCamera)
        {
            Camera sceneCamera = Camera.main;
            if (sceneCamera == null)
                return Failure(command, "camera_not_found", "No MainCamera was found. Assign the XR camera the MainCamera tag or pass an explicit world position with inFrontOfCamera=false.");
            position = sceneCamera.transform.position + sceneCamera.transform.forward * arguments.distance;
        }

        GameObject created = GameObject.CreatePrimitive(primitive);
        created.name = arguments.name;
        created.transform.SetPositionAndRotation(position, Quaternion.Euler(rotation));
        created.transform.localScale = scale;

        var data = new CreatedObjectData
        {
            name = created.name,
            entityId = created.GetEntityId().ToString(),
            primitive = primitive.ToString(),
            position = created.transform.position,
            rotationEuler = created.transform.eulerAngles,
            scale = created.transform.localScale
        };
        return Success(command, primitive + " created at runtime.", JsonUtility.ToJson(data));
    }

    private static RuntimeCommandResult Success(RuntimeCommand command, string message, string dataJson)
    {
        return new RuntimeCommandResult
        {
            requestId = command.requestId,
            success = true,
            code = "ok",
            message = message,
            dataJson = dataJson
        };
    }

    private sealed class RuntimeCommandRouter
    {
        private readonly Dictionary<string, Func<RuntimeCommand, RuntimeCommandResult>> handlers =
            new Dictionary<string, Func<RuntimeCommand, RuntimeCommandResult>>(StringComparer.Ordinal);

        public void Register(string name, Func<RuntimeCommand, RuntimeCommandResult> handler)
        {
            handlers.Add(name, handler);
        }

        public RuntimeCommandResult Route(RuntimeCommand command)
        {
            if (string.IsNullOrWhiteSpace(command.requestId))
                return Failure(command, "missing_request_id", "requestId is required.");
            if (string.IsNullOrWhiteSpace(command.command))
                return Failure(command, "missing_command", "command is required.");
            if (string.IsNullOrWhiteSpace(command.argumentsJson))
                command.argumentsJson = "{}";

            // Validate that argumentsJson is a JSON object before a handler sees it.
            if (!IsJsonObject(command.argumentsJson))
                return Failure(command, "invalid_arguments", "argumentsJson must be a JSON object.");
            if (!handlers.TryGetValue(command.command, out var handler))
                return Failure(command, "unknown_command", "Command is not registered: " + command.command);

            try
            {
                return handler(command);
            }
            catch (Exception exception)
            {
                return Failure(command, "execution_error", exception.Message);
            }
        }

        private static bool IsJsonObject(string json)
        {
            string value = json.Trim();
            if (value.Length < 2 || value[0] != '{' || value[value.Length - 1] != '}') return false;
            try
            {
                JsonUtility.FromJson<ArgumentsProbe>(value);
                return true;
            }
            catch { return false; }
        }

        [Serializable] private sealed class ArgumentsProbe { public string unused; }

        private static RuntimeCommandResult Failure(RuntimeCommand command, string code, string message)
        {
            return new RuntimeCommandResult
            {
                requestId = command.requestId,
                success = false,
                code = code,
                message = message,
                dataJson = "{}"
            };
        }
    }

    private static RuntimeCommandResult Failure(RuntimeCommand command, string code, string message)
    {
        return new RuntimeCommandResult
        {
            requestId = command.requestId,
            success = false,
            code = code,
            message = message,
            dataJson = "{}"
        };
    }
}
