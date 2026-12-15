// Reads the indexed, untransformed mesh profile written by our importer.
export function readLayer(buffer, allocateId) {
  const file = new DataView(buffer);
  if (file.getUint32(0, true) !== 0x46546c67 || file.getUint32(4, true) !== 2 || file.getUint32(8, true) !== buffer.byteLength) {
    throw new Error('Invalid GLB header');
  }
  const jsonBytes = file.getUint32(12, true);
  const binaryHeader = 20 + jsonBytes;
  if (file.getUint32(16, true) !== 0x4e4f534a || file.getUint32(binaryHeader + 4, true) !== 0x004e4942 ||
      binaryHeader + 8 + file.getUint32(binaryHeader, true) !== buffer.byteLength) throw new Error('Invalid GLB chunks');
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, jsonBytes)));
  const offset = binaryHeader + 8;
  const elements = doc.scenes[doc.scene].nodes.map(index => {
    const node = doc.nodes[index];
    const [primitive] = doc.meshes[node.mesh].primitives;
    return {node, position: doc.accessors[primitive.attributes.POSITION], index: doc.accessors[primitive.indices]};
  });
  const vertices = elements.reduce((total, e) => total + e.position.count, 0);
  const count = elements.reduce((total, e) => total + e.index.count, 0);
  const positions = new Float32Array(vertices * 3);
  const ids = new Uint32Array(vertices);
  const indices = new Uint32Array(count);
  const startOf = accessor => offset + (doc.bufferViews[accessor.bufferView].byteOffset ?? 0) + (accessor.byteOffset ?? 0);
  let base = 0;
  let cursor = 0;
  for (const {node, position, index} of elements) {
    const id = allocateId(node.extras.elementId, node.name);
    positions.set(new Float32Array(buffer, startOf(position), position.count * 3), base * 3);
    ids.fill(id, base, base + position.count);
    const ArrayType = index.componentType === 5123 ? Uint16Array : Uint32Array;
    for (const vertex of new ArrayType(buffer, startOf(index), index.count)) indices[cursor++] = base + vertex;
    base += position.count;
  }
  return {positions, ids, indices, color: doc.materials[0].pbrMetallicRoughness.baseColorFactor.slice(0, 3)};
}
