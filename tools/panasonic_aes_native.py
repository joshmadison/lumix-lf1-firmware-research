"""Explicit opt-in ctypes backend, validated before use. Does not build/load on import."""
import ctypes
import hashlib
from pathlib import Path
import panasonic_aes as reference


class NativeAES:
    def __init__(self, path):
        self.path = Path(path).resolve(strict=True)
        self.sha256 = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.lib = ctypes.CDLL(str(self.path))
        self.fn = self.lib.lf1_aes_decrypt
        self.fn.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                           ctypes.c_void_p, ctypes.c_void_p,
                           ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
        self.fn.restype = ctypes.c_int
        self.validate()

    def decrypt(self, data, key, iv, rounds, cbc):
        if len(data)%16 or len(key)!=16 or len(iv)!=16 or not 1<=rounds<=10:
            raise ValueError('invalid native AES arguments')
        output=ctypes.create_string_buffer(len(data))
        if self.fn(data,len(data),key,iv,rounds,int(cbc),output):
            raise ValueError('native AES failed')
        return output.raw

    def validate(self):
        reference.selftest()
        for rounds in (5,10):
            key=bytes(range(16));iv=bytes(range(16,32))
            for size in (16,32,112):
                ct=bytes((i*37+5)%256 for i in range(size))
                for cbc in (False,True):
                    expected=(reference.cbc_decrypt(ct,key,iv,rounds) if cbc
                              else reference.ecb_decrypt(ct,key,rounds))
                    if self.decrypt(ct,key,iv,rounds,cbc)!=expected:
                        raise RuntimeError('native codec disagrees with validated reference')

    def cbc_decrypt(self,data,key,iv,rounds):
        return self.decrypt(data,key,iv,rounds,True)

    def ecb_decrypt(self,data,key,rounds):
        return self.decrypt(data,key,bytes(16),rounds,False)
